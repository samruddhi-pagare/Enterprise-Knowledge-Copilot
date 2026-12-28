"""Operations shared by the CLI and the web app."""
import json
import shutil
from pathlib import Path

from . import config
from .access import Directory
from .generation import Copilot, OllamaLLM
from .ingestion import SUPPORTED, load_chunks
from .retrieval import Index, LocalEmbedder


def build_copilot(data_dir: Path | None = None) -> Copilot:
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
        if path.suffix.lower() not in SUPPORTED:
            continue
        if path.name not in directory.documents() and path.name in manifest:
            directory.set_document(path.name, **manifest[path.name])
        total += _index_file(copilot, path)
    return total


def upload(copilot: Copilot, user: str, path: Path, roles: list[str]) -> int:
    name = path.name
    if path.suffix.lower() not in SUPPORTED:
        raise ValueError(f"Unsupported file type: {name}")
    copilot.directory.check_upload(user, name, roles)
    if not load_chunks(path):
        raise ValueError("No text could be extracted (scanned documents are not supported)")
    stored = copilot.directory.acl_path.parent / "uploads" / name
    stored.parent.mkdir(parents=True, exist_ok=True)
    if path.resolve() != stored.resolve():
        shutil.copyfile(path, stored)
    copilot.directory.set_document(name, roles, owner=user)
    return _index_file(copilot, stored)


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


def _index_file(copilot: Copilot, path: Path) -> int:
    entry = copilot.directory.document(path.name)
    chunks = load_chunks(path)
    copilot.index.add(chunks, entry["roles"], entry["owner"], entry["status"])
    return len(chunks)
