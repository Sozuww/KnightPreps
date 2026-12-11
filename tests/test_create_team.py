from io import StringIO
from unittest.mock import patch

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import App
from database import Base
from models import Athlete, AthleteGame, School, Team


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


@pytest.fixture
def admin_school(db_session):
    """Creates a program manager (admin) school account."""
    school = School(
        name="Menlo School",
        city="Atherton",
        username="MenloAdmin",
        password="admin_password",
        role="admin",
    )
    db_session.add(school)
    db_session.commit()
    return school


@pytest.fixture
def regular_school(db_session):
    """Creates a regular non-admin school account."""
    school = School(
        name="Menlo School",
        city="Atherton",
        username="Menlo",
        password="knights",
        role="user",
    )
    db_session.add(school)
    db_session.commit()
    return school


def test_admin_can_create_team_with_defaults_and_no_roster(db_session, admin_school):
    """Admin can create a new sport/team with default gender and no initial roster."""
    team = admin_school.create_team(
        session=db_session,
        name="Softball",
        coaches="Alex Rivera",
        season="Spring",
        year=2026,
    )

    assert team.team_id is not None
    assert team.school_id == admin_school.school_id
    assert team.name == "Softball"
    assert team.coaches == "Alex Rivera"
    assert team.season == "Spring"
    assert team.year == 2026
    assert team.gender == "Coed"
    assert team.athlete_games == []


def test_admin_can_create_team_with_roster_ids(db_session, admin_school):
    """Admin can link existing athletes to a newly created team."""
    a1 = Athlete(name="Jordan Lee", grade=11, gender="F")
    a2 = Athlete(name="Taylor Brooks", grade=12, gender="F")
    db_session.add_all([a1, a2])
    db_session.commit()

    team = admin_school.create_team(
        session=db_session,
        name="Varsity Softball",
        coaches="Alex Rivera",
        season="Spring",
        year=2026,
        gender="Girls",
        athlete_ids=[a1.athlete_id, a2.athlete_id],
    )

    links = db_session.query(AthleteGame).filter(AthleteGame.team_id == team.team_id).all()
    assert len(links) == 2
    assert {link.athlete_id for link in links} == {a1.athlete_id, a2.athlete_id}


def test_regular_user_cannot_create_team(db_session, regular_school):
    """Non-admin accounts are rejected when calling create_team."""
    with pytest.raises(ValueError, match="admin"):
        regular_school.create_team(
            session=db_session,
            name="Softball",
            coaches="Alex Rivera",
            season="Spring",
            year=2026,
        )

    assert db_session.query(Team).count() == 0


def test_duplicate_team_is_rejected(db_session, admin_school):
    """Creating a second team with same school, name, season, and year raises ValueError."""
    admin_school.create_team(
        session=db_session,
        name="Softball",
        coaches="Alex Rivera",
        season="Spring",
        year=2026,
    )

    with pytest.raises(ValueError, match="already exists"):
        admin_school.create_team(
            session=db_session,
            name="softball",
            coaches="Other Coach",
            season="spring",
            year=2026,
        )


@pytest.mark.parametrize(
    "bad_kwargs",
    [
        {"name": "", "coaches": "Coach A", "season": "Spring", "year": 2026},
        {"name": "Softball", "coaches": "   ", "season": "Spring", "year": 2026},
        {"name": "Softball", "coaches": "Coach A", "season": "", "year": 2026},
        {"name": "Softball", "coaches": "Coach A", "season": "Spring", "year": 1800},
        {"name": "Softball", "coaches": "Coach A", "season": "Spring", "year": True},
    ],
)
def test_invalid_team_fields_raise_value_error(db_session, admin_school, bad_kwargs):
    """Invalid team fields raise ValueError and do not leave partial rows."""
    with pytest.raises(ValueError):
        admin_school.create_team(session=db_session, **bad_kwargs)

    assert db_session.query(Team).count() == 0


def test_invalid_athlete_id_rolls_back_team(db_session, admin_school):
    """If an athlete_id does not exist, team creation rolls back cleanly."""
    with pytest.raises(ValueError, match="Athlete with ID 9999 does not exist"):
        admin_school.create_team(
            session=db_session,
            name="Softball",
            coaches="Alex Rivera",
            season="Spring",
            year=2026,
            athlete_ids=[9999],
        )

    assert db_session.query(Team).filter(Team.name == "Softball").first() is None


def test_app_login_sets_current_school_and_prompt_add_team_works(db_session, admin_school):
    """Logging in as admin sets current_school and lets prompt_add_team create a team."""
    app = App()
    assert app.login(db_session, "MenloAdmin", "admin_password") is True
    assert app.current_school is not None
    assert app.current_school.school_id == admin_school.school_id

    user_inputs = iter([
        "2",          # Mode: create new sport / program for a year
        "Softball",   # Sport / Team Name
        "Alex Rivera",# Coach Name(s)
        "Spring",     # Season
        "2026",       # Year
        "",           # Gender -> defaults to Coed
        "",           # Athlete IDs -> press Enter to skip
    ])

    with patch("builtins.input", side_effect=lambda _: next(user_inputs)), patch("sys.stdout", new=StringIO()) as fake_out:
        created = app.prompt_add_team(db_session)

    assert created is not None
    assert created.name == "Softball"
    assert "Success! Added Softball" in fake_out.getvalue()


def test_app_prompt_add_team_blocks_regular_user(db_session, regular_school):
    """Logging in as a regular user blocks prompt_add_team without creating a team."""
    app = App()
    assert app.login(db_session, "Menlo", "knights") is True

    with patch("builtins.input", side_effect=AssertionError("input should not be reached")), patch(
        "sys.stdout", new=StringIO()
    ) as fake_out:
        created = app.prompt_add_team(db_session)

    assert created is None
    assert "Could not add team" in fake_out.getvalue()
    assert db_session.query(Team).count() == 0