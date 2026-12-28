"""Command line interface: python -m src.cli --help"""
import argparse
from pathlib import Path

from . import config, service


def role_list(value: str) -> list[str]:
    """Comma-separated, so the option cannot swallow the argument that follows it."""
    return [role.strip() for role in value.split(",") if role.strip()]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m src.cli", description="Enterprise Knowledge Copilot")
    commands = parser.add_subparsers(dest="command", required=True)

    ingest = commands.add_parser("ingest", help="index a folder (default: sample_data)")
    ingest.add_argument("folder", nargs="?", type=Path, default=config.SAMPLE_DIR)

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

    roles = commands.add_parser("set-roles", help="admin: change a user's roles")
    roles.add_argument("--user", required=True)
    roles.add_argument("--roles", default=[], type=role_list, help="omit to remove all roles")
    roles.add_argument("target")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    copilot = service.build_copilot()
    try:
        if args.command == "ingest":
            print(f"Indexed {service.ingest_folder(copilot, args.folder)} chunks")
        elif args.command == "ask":
            answer = copilot.answer(args.user, args.question)
            print(answer.text)
            for hit in answer.cited:
                print(f"  source: {hit.source}, page {hit.page}, section '{hit.section}'")
        elif args.command == "upload":
            print(f"Indexed {service.upload(copilot, args.user, args.path, args.roles)} chunks")
        elif args.command == "set-access":
            service.set_access(copilot, args.user, args.source, args.roles, args.status)
            print("Access updated")
        else:
            copilot.directory.require_admin(args.user)
            copilot.directory.set_roles(args.target, args.roles)
            print("Roles updated")
    except (PermissionError, ValueError) as error:
        raise SystemExit(f"Error: {error}")


if __name__ == "__main__":
    main()
