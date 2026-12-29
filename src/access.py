"""Users, roles and document access lists.

These functions trust the user id they are given. The CLI and web app sign the user in first
with the demo-only check in auth.py (docs/DECISIONS.md, ADR-9).
"""
import json
from pathlib import Path

from . import config


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def _save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


class Directory:
    """Who holds which role, and who may read which document."""

    def __init__(self, data_dir: Path | None = None):
        data_dir = data_dir or config.DATA_DIR
        self.users_path = data_dir / "users.json"
        self.acl_path = data_dir / "acl.json"
        self.deleted_path = data_dir / "deleted.json"
        self.data_dir = data_dir

    def users(self) -> dict:
        return _load(self.users_path)

    def roles(self, user: str) -> list[str]:
        """Unknown users have no roles, so they can read nothing."""
        return [r for r in self.users().get(user, []) if r in config.ROLES]

    def set_roles(self, user: str, roles: list[str]) -> None:
        _check_roles(roles)
        _save(self.users_path, {**self.users(), user: sorted(set(roles))})

    def documents(self) -> dict:
        return _load(self.acl_path)

    def document(self, source: str) -> dict:
        """Documents without an entry are readable by nobody (default deny)."""
        return self.documents().get(source, {"roles": [], "owner": "", "status": "current"})

    def set_document(self, source: str, roles: list[str], owner: str, status: str = "current") -> None:
        _check_roles(roles)
        entry = {**self.documents().get(source, {}),
                 "roles": sorted(set(roles)), "owner": owner, "status": status}
        _save(self.acl_path, {**self.documents(), source: entry})
        if source in self.deleted():
            _save(self.deleted_path, {k: v for k, v in self.deleted().items() if k != source})

    def describe(self, source: str, **info) -> None:
        """Add facts about a document (chunk count, content hash). Never changes who can read it."""
        documents = self.documents()
        documents[source] = {**documents[source], **info}
        _save(self.acl_path, documents)

    def deleted(self) -> dict:
        return _load(self.deleted_path)

    def remove_document(self, source: str, by: str) -> None:
        _save(self.acl_path, {k: v for k, v in self.documents().items() if k != source})
        _save(self.deleted_path, {**self.deleted(), source: by})

    def check_delete(self, user: str, source: str) -> None:
        entry = self.documents().get(source)
        allowed = entry and (config.ADMIN_ROLE in self.roles(user)
                             or (entry["owner"] == user and set(self.roles(user)) - {"employee"}))
        if not allowed:  # same message for missing and forbidden, so names are not confirmed
            raise PermissionError("Only the owner or an administrator can delete this document")

    def require_admin(self, user: str) -> None:
        if config.ADMIN_ROLE not in self.roles(user):
            raise PermissionError(f"{user} is not allowed to manage access")

    def check_upload(self, user: str, source: str, grant: list[str]) -> None:
        """Content owners may publish to roles they hold, and replace only their own documents."""
        held = set(self.roles(user))
        if not held - {"employee"}:
            raise PermissionError("Only content owners can upload documents")
        if not grant or not set(grant) <= held | {"employee"}:
            raise PermissionError("You can only grant access to roles you hold, or employee")
        existing = self.documents().get(source)
        if existing and existing["owner"] != user:
            raise PermissionError("A document with this name belongs to another owner")


def _check_roles(roles: list[str]) -> None:
    unknown = set(roles) - set(config.ROLES)
    if unknown:
        raise ValueError(f"Unknown roles: {sorted(unknown)}")
