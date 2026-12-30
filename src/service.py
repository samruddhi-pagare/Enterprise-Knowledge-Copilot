"""Operations shared by the CLI and the web app."""
import hashlib
import json
import re
import shutil
from datetime import datetime
from pathlib import Path

from . import audit, config, history
from .access import Directory
from .generation import Copilot, OllamaLLM
from .ingestion import SUPPORTED, load_chunks
from .retrieval import Index, LocalEmbedder


def build_copilot(data_dir: Path | None = None) -> Copilot:
    folder = data_dir or config.DATA_DIR
    if config.OFFLINE and config.synced(folder):
        raise RuntimeError("EKC_OFFLINE=1 but the data folder is in a synced folder, so documents and "
                           "questions would be uploaded. Set EKC_DATA_DIR to a folder outside it.")
    return Copilot(Index(LocalEmbedder(), data_dir), Directory(data_dir), OllamaLLM())


def ingest_folder(copilot: Copilot, folder: Path = config.SAMPLE_DIR) -> int:
    """Load folder/docs using folder/manifest.json for access and folder/users.json for users.

    Access changes made later through the app are kept when a folder is ingested again.
    """
    directory = copilot.directory
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    for user, roles in json.loads((folder / "users.json").read_text(encoding="utf-8")).items():
        if user not in directory.users():
            directory.set_roles(user, roles)
    missing = [name for name in manifest if not (folder / "docs" / name).is_file()]
    if missing:
        raise ValueError(f"{len(missing)} documents in manifest.json are missing, e.g. {missing[0]}")
    total = 0
    for path in sorted((folder / "docs").iterdir()):
        if path.suffix.lower() not in SUPPORTED or path.name in directory.deleted():
            continue
        if path.name not in directory.documents() and path.name in manifest:
            directory.set_document(path.name, **manifest[path.name])
        total += _index_file(copilot, path)
    return total


# Text that reads like an order to an AI. A warning for people, not a defence: easy to reword around.
SUSPICIOUS = re.compile(r"(?i)ignore (all )?(previous|prior|above) instructions|system (message|prompt)|"
                        r"\bAI (assistants?|models?)\b|note to assistants|</\s*source")


def suspicious(chunks) -> bool:
    return any(SUSPICIOUS.search(c.text) for c in chunks)


def _validate(path: Path) -> None:
    if path.suffix.lower() not in SUPPORTED:
        raise ValueError(f"Unsupported file type: {path.name}")
    if path.stat().st_size > config.MAX_UPLOAD_BYTES:
        raise ValueError(f"File is larger than {config.MAX_UPLOAD_BYTES // (1024 * 1024)} MB")
    magic = {".pdf": b"%PDF", ".docx": b"PK"}.get(path.suffix.lower())
    with path.open("rb") as file:
        start = file.read(8)
    if magic and not start.startswith(magic):
        raise ValueError(f"The file content does not match its {path.suffix} name")


def _fingerprint(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def find_duplicate(copilot: Copilot, user: str, path: Path) -> str | None:
    """Another document with identical content. Only documents this user can see are compared, so the
    answer never reveals what exists behind someone else's permissions."""
    digest = _fingerprint(path)
    for name, entry in library(copilot, user).items():
        if name != path.name and entry.get("sha256") == digest:
            return name
    return None


def upload(copilot: Copilot, user: str, path: Path, roles: list[str]) -> int:
    name = path.name
    directory = copilot.directory
    _validate(path)
    directory.check_upload(user, name, roles)
    duplicate = find_duplicate(copilot, user, path)
    if duplicate:
        raise ValueError(f"This content is already stored as {duplicate}")
    if not load_chunks(path):
        raise ValueError("No text could be extracted (scanned documents are not supported)")
    stored = directory.data_dir / "uploads" / name
    stored.parent.mkdir(parents=True, exist_ok=True)
    if path.resolve() != stored.resolve():
        shutil.copyfile(path, stored)
    replaced = name in directory.documents()
    directory.set_document(name, roles, owner=user)
    count = _index_file(copilot, stored)
    audit.record("replace" if replaced else "upload", user, directory.data_dir, document=name,
                 roles=sorted(roles), chunks=count, suspicious=directory.document(name)["suspicious"])
    return count


def delete(copilot: Copilot, user: str, source: str) -> None:
    directory = copilot.directory
    directory.check_delete(user, source)
    copilot.index.delete(source)  # first, so it stops being answerable at once
    directory.remove_document(source, user)
    (directory.data_dir / "uploads" / source).unlink(missing_ok=True)  # never touches sample_data
    audit.record("delete", user, directory.data_dir, document=source)


def library(copilot: Copilot, user: str) -> dict:
    """Documents whose existence this user may know about: readable, owned, or all for an admin."""
    roles = set(copilot.directory.roles(user))
    return {name: entry for name, entry in sorted(copilot.directory.documents().items())
            if config.ADMIN_ROLE in roles or roles & set(entry["roles"]) or entry["owner"] == user}


def passages(copilot: Copilot, user: str, source: str):
    """Managing a document does not grant reading it: only the user's roles do."""
    return copilot.index.passages(source, copilot.directory.roles(user))


def ask(copilot: Copilot, user: str, question: str):
    """Answer, and record it in the audit log (no text) and the user's own history."""
    answer = copilot.answer(user, question)
    data_dir = copilot.directory.data_dir
    audit.record("ask", user, data_dir, refused=answer.refused, reason=answer.reason,
                 cited=sorted({h.source for h in answer.cited}))
    history.add(user, question, answer, data_dir)
    return answer


def set_access(copilot: Copilot, admin: str, source: str, roles: list[str], status: str = "current") -> None:
    directory = copilot.directory
    directory.require_admin(admin)
    unknown = set(roles) - set(config.ROLES)
    if unknown:
        raise ValueError(f"Unknown roles: {sorted(unknown)}")
    if source not in directory.documents():
        raise ValueError(f"Unknown document: {source}")
    # Index first: retrieval enforces what the index says, so a revocation must land there before
    # anything reports it as done.
    copilot.index.set_access(source, roles, status)
    directory.set_document(source, roles, directory.document(source)["owner"], status)
    audit.record("access", admin, directory.data_dir, document=source, roles=sorted(roles), status=status)


def _index_file(copilot: Copilot, path: Path) -> int:
    entry = copilot.directory.document(path.name)
    chunks = load_chunks(path)
    copilot.index.add(chunks, entry["roles"], entry["owner"], entry["status"])
    if path.name in copilot.directory.documents():
        copilot.directory.describe(path.name, chunks=len(chunks), sha256=_fingerprint(path),
                                   indexed_at=datetime.now().isoformat(timespec="seconds"),
                                   suspicious=suspicious(chunks))
    return len(chunks)
