"""
Shared fixtures for all test files in this folder.
pytest finds this file automatically, so test files
never need to import from it.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from database import Base
from models import School, Team, Athlete, AthleteGame


@pytest.fixture
def login_session():
    """Create an in-memory session with one school account."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = Session(engine)
    session.add(School(
        name="Menlo School",
        city="Atherton",
        username="Menlo",
        password="knights",
    ))
    session.commit()

    yield session
    session.close()


@pytest.fixture
def db_session():
    """Set up an in-memory database with a school, team, and athlete."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = Session(engine)

    school = School(name="Menlo School", city="Atherton")
    session.add(school)

    team = Team(
        school=school,
        name="Varsity Football",
        coaches="Todd Smith (Head Coach)",
        season="Fall",
        year=2026,
        gender="Boys",
    )
    session.add(team)

    athlete = Athlete(name="Jordan Lee", grade=11, gender="M")
    session.add(athlete)
    session.add(AthleteGame(athlete=athlete, team=team))
    session.commit()

    yield session
    session.close()
