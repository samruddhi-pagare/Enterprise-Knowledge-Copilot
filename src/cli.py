"""Command line interface: python -m src.cli --help

Commands that act as a user ask for that user's password (demo-only sign-in, see src/auth.py).
It is read from a hidden prompt, or from EKC_PASSWORD for scripts.
"""
import argparse
import getpass
import json
import os
import secrets
from pathlib import Path

from . import audit, config, service
from .access import Directory
from .auth import Passwords


def role_list(value: str) -> list[str]:
    """Comma-separated, so the option cannot swallow the argument that follows it."""
    return [role.strip() for role in value.split(",") if role.strip()]


def sign_in(user: str, passwords: Passwords) -> None:
    password = os.getenv("EKC_PASSWORD") or getpass.getpass(f"Password for {user}: ")
    ok = passwords.verify(user, password)
    audit.record("sign_in" if ok else "sign_in_failed", user, passwords.path.parent)
    if not ok:
        raise PermissionError("Sign-in failed. To create demo passwords: python -m src.cli demo-passwords")


def create_demo_passwords(directory: Directory, passwords: Passwords) -> None:
    """Give every user without a password a random one, shown once and never written to disk."""
    users = directory.users() or json.loads((config.SAMPLE_DIR / "users.json").read_text(encoding="utf-8"))
    missing = [user for user in sorted(users) if not passwords.has(user)]
    for user in missing:
        password = secrets.token_urlsafe(12)
        passwords.set(user, password)
        print(f"{user:16s} {password}")
    print("DEMO ONLY. Copy these now; they are not shown again." if missing else
          f"Every user already has a password. To reset all, delete {passwords.path}")


def change_password(user: str, directory: Directory, passwords: Passwords) -> None:
    users = directory.users() or json.loads((config.SAMPLE_DIR / "users.json").read_text(encoding="utf-8"))
    if user not in users:
        raise ValueError(f"Unknown user: {user}")
    if passwords.has(user):
        sign_in(user, passwords)
    password = getpass.getpass("New password: ")
    if password != getpass.getpass("Repeat it: "):
        raise ValueError("The passwords do not match")
    passwords.set(user, password)
    audit.record("password_set", user, passwords.path.parent)
    print("Password set")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m src.cli", description="Enterprise Knowledge Copilot")
    commands = parser.add_subparsers(dest="command", required=True)

    ingest = commands.add_parser("ingest", help="index a folder (default: sample_data)")
    ingest.add_argument("folder", nargs="?", type=Path, default=config.SAMPLE_DIR)

    commands.add_parser("demo-passwords", help="create random demo passwords, shown once")
    password = commands.add_parser("set-password", help="set or change one user's password")
    password.add_argument("--user", required=True)

    ask = commands.add_parser("ask", help="ask a question as a user")
    ask.add_argument("--user", required=True)
    ask.add_argument("question")

    upload = commands.add_parser("upload", help="upload one document")
    upload.add_argument("--user", required=True)
    upload.add_argument("--roles", required=True, type=role_list, help="e.g. employee,hr")
    upload.add_argument("path", type=Path)

    access = commands.add_parser("set-access", help="admin: change who can read a document")
    access.add_argument("--user", required=True)
    access.add_argument("--roles", default=[], type=role_list, help="omit to hide from everyone")
    access.add_argument("--status", default="current", choices=["current", "superseded"])
    access.add_argument("source")

    delete = commands.add_parser("delete", help="owner or admin: remove a document")
    delete.add_argument("--user", required=True)
    delete.add_argument("source")

    log = commands.add_parser("audit", help="admin: show recent events and check the log")
    log.add_argument("--user", required=True)

    roles = commands.add_parser("set-roles", help="admin: change a user's roles")
    roles.add_argument("--user", required=True)
    roles.add_argument("--roles", default=[], type=role_list, help="omit to remove all roles")
    roles.add_argument("target")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    try:
        if args.command == "demo-passwords":
            create_demo_passwords(Directory(), Passwords())
            return
        if args.command == "set-password":
            change_password(args.user, Directory(), Passwords())
            return
        if args.command != "ingest":
            sign_in(args.user, Passwords())
        copilot = service.build_copilot()
        if args.command == "ingest":
            print(f"Indexed {service.ingest_folder(copilot, args.folder)} chunks")
        elif args.command == "ask":
            answer = service.ask(copilot, args.user, args.question)
            print(answer.text)
            for hit in answer.cited:
                print(f"  source: {hit.source}, page {hit.page}, section '{hit.section}'")
        elif args.command == "upload":
            print(f"Indexed {service.upload(copilot, args.user, args.path, args.roles)} chunks")
        elif args.command == "delete":
            service.delete(copilot, args.user, args.source)
            print("Deleted")
        elif args.command == "audit":
            copilot.directory.require_admin(args.user)
            for entry in audit.read()[-20:]:
                print(json.dumps({k: v for k, v in entry.items() if k not in ("hash", "previous")}))
            print("Log chain intact" if audit.intact() else "WARNING: the log has been altered")
        elif args.command == "set-access":
            service.set_access(copilot, args.user, args.source, args.roles, args.status)
            print("Access updated")
        else:
            copilot.directory.require_admin(args.user)
            copilot.directory.set_roles(args.target, args.roles)
            audit.record("roles", args.user, target=args.target, roles=sorted(args.roles))
            print("Roles updated")
    except (PermissionError, ValueError) as error:
        raise SystemExit(f"Error: {error}")


if __name__ == "__main__":
    main()
