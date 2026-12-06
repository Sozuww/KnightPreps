import pytest

from app import App


def test_login_accepts_case_insensitive_username(login_session, capsys):
    app = App()

    assert app.login(login_session, "menlo", "knights") is True
    assert capsys.readouterr().out.strip() == "Welcome, Menlo!"


def test_login_rejects_unknown_username(login_session, capsys):
    app = App()

    assert app.login(login_session, "unknown", "knights") is False
    assert capsys.readouterr().out.strip() == "Invalid username or password."


@pytest.mark.parametrize(
    ("username", "password", "message"),
    [
        ("", "knights", "Username cannot be empty."),
        ("   ", "knights", "Username cannot be empty."),
        ("Menlo", "", "Password cannot be empty."),
    ],
)
def test_login_rejects_empty_values(login_session, capsys, username, password, message):
    app = App()

    assert app.login(login_session, username, password) is False
    assert capsys.readouterr().out.strip() == message


def test_login_password_is_case_sensitive(login_session, capsys):
    app = App()

    assert app.login(login_session, "Menlo", "Knights") is False
    assert capsys.readouterr().out.strip() == "Invalid username or password."
