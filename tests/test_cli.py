from pathlib import Path

from src.cli import build_parser


def test_roles_do_not_swallow_the_following_argument():
    parse = build_parser().parse_args
    upload = parse(["upload", "--user", "a", "--roles", "employee,hr", "file.md"])
    assert (upload.roles, upload.path) == (["employee", "hr"], Path("file.md"))
    access = parse(["set-access", "--user", "a", "--roles", "hr", "file.md"])
    assert (access.roles, access.source) == (["hr"], "file.md")


def test_a_command_acting_as_a_user_needs_their_password(tmp_path, monkeypatch):
    import secrets

    import pytest

    from src import cli
    from src.auth import Passwords

    passwords = Passwords(tmp_path)
    right = secrets.token_urlsafe(12)
    passwords.set("new_hire", right)
    monkeypatch.setenv("EKC_PASSWORD", secrets.token_urlsafe(12))
    with pytest.raises(PermissionError):
        cli.sign_in("new_hire", passwords)
    monkeypatch.setenv("EKC_PASSWORD", right)
    cli.sign_in("new_hire", passwords)
    with pytest.raises(PermissionError):
        cli.sign_in("security_admin", passwords)


def test_ranking_metrics():
    from src import evaluation

    row = {"expect": "answer", "gold": ["b"], "retrieved_files": ["a", "b", "b", "c"], "refused": True,
           "correct": False, "prompt_tokens": 0, "forbidden_hit": False, "passed": False,
           "category": "x", "total_seconds": 1.0, "retrieval_seconds": 0.1, "output_tokens": 0}
    summary = evaluation.summarise([row])
    assert summary["mean_reciprocal_rank"]["value"] == 0.5
    assert (summary["precision_at_1"]["n"], summary["precision_at_3"]["n"], summary["precision_at_3"]["of"]) == (0, 2, 3)
