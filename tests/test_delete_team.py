from unittest.mock import patch

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import App
from database import Base
from models import Athlete, AthleteGame, Game, School, Team


@pytest.fixture
def db_session():
    """Creates a clean in-memory SQLite session for each test."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


def make_school(session, role, username, name="Menlo School"):
    """Adds a school account with the given role."""
    school = School(
        name=name,
        city="Atherton",
        username=username,
        password="password",
        role=role,
    )
    session.add(school)
    session.commit()
    return school


def make_team(session, school):
    """Adds a team with one game and one rostered athlete."""
    team = Team(
        school=school,
        name="Softball",
        coaches="Alex Rivera",
        season="Spring",
        year=2026,
        gender="Girls",
    )
    athlete = Athlete(name="Jordan Lee", grade=11, gender="F")
    session.add_all([
        team,
        athlete,
        AthleteGame(athlete=athlete, team=team),
        Game(team=team, opponent="Eagles", location="Home", date="2026-04-01"),
    ])
    session.commit()
    return team


def test_admin_can_delete_team_with_its_games_and_roster(db_session):
    """Deleting a team also removes its games and roster links, but keeps athletes."""
    admin = make_school(db_session, "admin", "MenloAdmin")
    team_id = make_team(db_session, admin).team_id

    admin.delete_team(db_session, team_id)

    assert db_session.get(Team, team_id) is None
    assert db_session.query(Game).count() == 0
    assert db_session.query(AthleteGame).count() == 0
    assert db_session.query(Athlete).count() == 1


def test_regular_user_cannot_delete_team(db_session):
    """Non-admin accounts are rejected and the team is left alone."""
    admin = make_school(db_session, "admin", "MenloAdmin")
    regular = make_school(db_session, "user", "Menlo")
    team_id = make_team(db_session, admin).team_id

    with pytest.raises(ValueError, match="admin"):
        regular.delete_team(db_session, team_id)

    assert db_session.get(Team, team_id) is not None
    assert db_session.query(Game).count() == 1


def test_admin_can_delete_team_made_by_schools_other_account(db_session):
    """The admin account can delete teams owned by its school's regular account."""
    regular = make_school(db_session, "user", "Menlo")
    admin = make_school(db_session, "admin", "MenloAdmin")
    team_id = make_team(db_session, regular).team_id

    admin.delete_team(db_session, team_id)

    assert db_session.get(Team, team_id) is None


def test_delete_unknown_team_is_rejected(db_session):
    """Deleting a team ID that does not exist raises ValueError."""
    admin = make_school(db_session, "admin", "MenloAdmin")

    with pytest.raises(ValueError, match="Team does not exist."):
        admin.delete_team(db_session, 999)


def test_admin_cannot_delete_another_schools_team(db_session):
    """An admin can only delete teams that belong to their own school."""
    admin = make_school(db_session, "admin", "MenloAdmin")
    other_admin = make_school(db_session, "admin", "OtherAdmin", name="Other School")
    team_id = make_team(db_session, admin).team_id

    with pytest.raises(ValueError, match="Team does not exist."):
        other_admin.delete_team(db_session, team_id)

    assert db_session.get(Team, team_id) is not None


def test_prompt_delete_team_requires_confirmation(db_session, capsys):
    """The CLI prompt keeps the team on 'n' and deletes it on 'y'."""
    admin = make_school(db_session, "admin", "MenloAdmin")
    team_id = make_team(db_session, admin).team_id
    app = App()
    app.current_school = admin

    with patch("builtins.input", side_effect=[str(team_id), "n"]):
        assert app.prompt_delete_team(db_session) is False
    assert db_session.get(Team, team_id) is not None

    with patch("builtins.input", side_effect=[str(team_id), "y"]):
        assert app.prompt_delete_team(db_session) is True
    assert db_session.get(Team, team_id) is None
    assert "Success! Deleted Softball (Spring 2026)." in capsys.readouterr().out


def test_prompt_delete_team_denies_regular_user(db_session, capsys):
    """The CLI prompt refuses non-admins before asking for a team."""
    admin = make_school(db_session, "admin", "MenloAdmin")
    regular = make_school(db_session, "user", "Menlo")
    team_id = make_team(db_session, admin).team_id
    app = App()
    app.current_school = regular

    with patch("builtins.input", side_effect=AssertionError("should not prompt")):
        assert app.prompt_delete_team(db_session) is False

    assert "Access denied" in capsys.readouterr().out
    assert db_session.get(Team, team_id) is not None
