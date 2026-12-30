import secrets

import pytest

from src import audit
from src.auth import LOCK_SECONDS, MAX_FAILURES, UNKNOWN_USER, Passwords

# Generated per test run, so no password is ever written in the repository.
RIGHT, WRONG = secrets.token_urlsafe(12), secrets.token_urlsafe(12)


@pytest.fixture
def clock():
    return [1000.0]


@pytest.fixture
def passwords(tmp_path, clock):
    passwords = Passwords(tmp_path, clock=lambda: clock[0])
    passwords.set("hr_owner", RIGHT)
    return passwords


def test_only_the_right_password_for_that_user_signs_in(passwords):
    assert passwords.verify("hr_owner", RIGHT)
    assert not passwords.verify("hr_owner", WRONG)
    assert not passwords.verify("new_hire", RIGHT)
    assert not passwords.verify("hr_owner", "")


def test_password_is_not_stored(passwords):
    assert RIGHT not in passwords.path.read_text()


def test_account_locks_after_repeated_failures_then_reopens(passwords, clock):
    for _ in range(MAX_FAILURES):
        passwords.verify("hr_owner", WRONG)
    assert not passwords.verify("hr_owner", RIGHT)
    clock[0] += LOCK_SECONDS + 1
    assert passwords.verify("hr_owner", RIGHT)


def test_short_passwords_are_rejected(tmp_path):
    with pytest.raises(ValueError):
        Passwords(tmp_path).set("a", "short")


def test_text_typed_as_the_user_name_is_never_logged(passwords):
    typed = secrets.token_urlsafe(12)  # a password in the wrong box
    assert not passwords.sign_in(typed, "")
    assert not passwords.sign_in("hr_owner", WRONG)
    assert passwords.sign_in("hr_owner", RIGHT)
    log = (passwords.path.parent / "audit.jsonl").read_text()
    assert typed not in log and RIGHT not in log and WRONG not in log
    assert [e["user"] for e in audit.read(passwords.path.parent)] == [UNKNOWN_USER, "hr_owner", "hr_owner"]
