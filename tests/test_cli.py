from pathlib import Path

from src.cli import build_parser


def test_roles_do_not_swallow_the_following_argument():
    parse = build_parser().parse_args
    upload = parse(["upload", "--user", "a", "--roles", "employee,hr", "file.md"])
    assert (upload.roles, upload.path) == (["employee", "hr"], Path("file.md"))
    access = parse(["set-access", "--user", "a", "--roles", "hr", "file.md"])
    assert (access.roles, access.source) == (["hr"], "file.md")
