"""Vector index with permission filtering applied inside the query."""
from dataclasses import dataclass
from pathlib import Path

import chromadb
from chromadb.config import Settings

from . import config
from .ingestion import Chunk


@dataclass
class Hit:
    source: str
    page: int
    section: str
    text: str
    score: float
    roles: list[str]


class LocalEmbedder:
    def __init__(self, model: str = config.EMBED_MODEL):
        from sentence_transformers import SentenceTransformer

        # Use the copy on this machine without asking the model hub whether it has changed.
        try:
            self.model = SentenceTransformer(model, device="cpu", local_files_only=True)
        except (OSError, ValueError) as error:
            if config.OFFLINE:
                raise RuntimeError(f"{model} is not on this machine. Run once with EKC_OFFLINE unset "
                                   "and an internet connection to download it.") from error
            self.model = SentenceTransformer(model, device="cpu")  # first run only

    def documents(self, texts: list[str]) -> list[list[float]]:
        return self.model.encode(texts, normalize_embeddings=True).tolist()

    def query(self, text: str) -> list[float]:
        return self.documents([config.QUERY_PREFIX + text])[0]


def _access_fields(roles: list[str], status: str) -> dict:
    fields = {f"role_{role}": role in roles for role in config.ROLES}
    return {**fields, "current": status == "current"}


class Index:
    def __init__(self, embedder, data_dir: Path | None = None):
        path = (data_dir or config.DATA_DIR) / "index"
        client = chromadb.PersistentClient(str(path), settings=Settings(anonymized_telemetry=False))
        self.collection = client.get_or_create_collection("chunks", metadata={"hnsw:space": "cosine"})
        self.embedder = embedder

    def add(self, chunks: list[Chunk], roles: list[str], owner: str, status: str = "current") -> None:
        """Replace everything stored for these sources."""
        for source in {c.source for c in chunks}:
            self.collection.delete(where={"source": source})
        if not chunks:
            return
        texts = [f"{Path(c.source).stem.replace('_', ' ')}. {c.section}. {c.text}" for c in chunks]
        self.collection.add(
            ids=[f"{c.source}:{i}" for i, c in enumerate(chunks)],
            embeddings=self.embedder.documents(texts),
            documents=[c.text for c in chunks],
            metadatas=[{"source": c.source, "page": c.page, "section": c.section, "owner": owner,
                        **_access_fields(roles, status)} for c in chunks],
        )

    def delete(self, source: str) -> None:
        self.collection.delete(where={"source": source})

    def passages(self, source: str, roles: list[str]) -> list[Hit]:
        """One document's passages, only if the roles may read it."""
        if not set(roles) & set(config.ROLES):
            return []
        stored = self.collection.get(where={"source": source})
        rows = sorted(zip(stored["ids"], stored["documents"], stored["metadatas"]),
                      key=lambda row: int(row[0].rsplit(":", 1)[1]))
        hits = []
        for _, text, meta in rows:
            readers = [r for r in config.ROLES if meta[f"role_{r}"]]
            if set(readers) & set(roles):
                hits.append(Hit(meta["source"], meta["page"], meta["section"], text, 1.0, readers))
        return hits

    def set_access(self, source: str, roles: list[str], status: str) -> None:
        """Change who can read a document without re-embedding it."""
        ids = self.collection.get(where={"source": source})["ids"]
        if ids:
            fields = _access_fields(roles, status)
            self.collection.update(ids=ids, metadatas=[fields] * len(ids))

    def search(self, question: str, roles: list[str], k: int = config.TOP_K) -> list[Hit]:
        """Return the k best chunks among those the roles may read. No roles, no results."""
        allowed = [{f"role_{r}": True} for r in roles if r in config.ROLES]
        if not allowed or self.collection.count() == 0:
            return []
        role_filter = allowed[0] if len(allowed) == 1 else {"$or": allowed}
        result = self.collection.query(
            query_embeddings=[self.embedder.query(question)],
            n_results=k,
            where={"$and": [role_filter, {"current": True}]},
        )
        hits = []
        for text, meta, distance in zip(result["documents"][0], result["metadatas"][0], result["distances"][0]):
            readers = [r for r in config.ROLES if meta[f"role_{r}"]]
            if not set(readers) & set(roles):  # fail closed if the filter is ever wrong
                raise RuntimeError("Permission filter returned a disallowed chunk")
            hits.append(Hit(meta["source"], meta["page"], meta["section"], text, 1 - distance, readers))
        return hits
