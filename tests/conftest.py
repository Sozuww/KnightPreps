"""
Shared fixtures for all test files in this folder.
pytest finds this file automatically, so test files
never need to import from it.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from database import Base
from models import School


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
