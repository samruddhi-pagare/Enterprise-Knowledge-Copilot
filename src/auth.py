"""DEMO-ONLY sign-in. It stops a user of the app picking someone else; it is not real security.

Passwords are never stored or committed: only a salted scrypt hash, in the gitignored data folder.
There is no SSO, MFA, expiry or server-side session, and anyone who can read or edit files on this
machine can get round it. Use the company identity provider for anything real (see ADR-9).
"""
import hashlib
import hmac
import json
import secrets
import time
from pathlib import Path

from . import audit, config

MAX_FAILURES = 5
LOCK_SECONDS = 300
MIN_LENGTH = 10
UNKNOWN_USER = "(unknown user)"


def _hash(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)


class Passwords:
    def __init__(self, data_dir: Path | None = None, clock=time.time):
        self.path = (data_dir or config.DATA_DIR) / "passwords.json"
        self.clock = clock

    def _read(self) -> dict:
        return json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {}

    def _write(self, data: dict) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps(data, indent=2), encoding="utf-8")
        temporary.replace(self.path)  # a crash mid-write cannot leave half a file

    def has(self, user: str) -> bool:
        return user in self._read()

    def set(self, user: str, password: str) -> None:
        if len(password) < MIN_LENGTH:
            raise ValueError(f"Use at least {MIN_LENGTH} characters")
        if user.lower() in password.lower():
            raise ValueError("The password must not contain the user name")
        salt = secrets.token_bytes(16)
        entry = {"salt": salt.hex(), "hash": _hash(password, salt).hex(), "failures": 0, "locked_until": 0}
        self._write({**self._read(), user: entry})

    def sign_in(self, user: str, password: str) -> bool:
        """Verify and write the audit log. A name that is not a user is never logged as typed:
        people type passwords into the user box."""
        ok = self.verify(user, password)
        audit.record("sign_in" if ok else "sign_in_failed", user if self.has(user) else UNKNOWN_USER,
                     self.path.parent)
        return ok

    def verify(self, user: str, password: str) -> bool:
        """False for a wrong password, an unknown user or a locked account, without saying which."""
        data = self._read()
        entry = data.get(user)
        if entry is None:
            _hash(password, b"0" * 16)  # take as long as for a real user
            return False
        if entry["locked_until"] > self.clock():
            return False
        if hmac.compare_digest(_hash(password, bytes.fromhex(entry["salt"])).hex(), entry["hash"]):
            entry["failures"] = 0
            self._write(data)
            return True
        entry["failures"] += 1
        if entry["failures"] >= MAX_FAILURES:
            entry.update(failures=0, locked_until=self.clock() + LOCK_SECONDS)
        self._write(data)
        return False
