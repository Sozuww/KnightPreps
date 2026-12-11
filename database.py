"""
The file that holds the logic to
initialize and connect to the database.
"""

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, Session

# Creates the engine to connect with our database.
# Set echo=True to see every SQL statement SQLAlchemy runs.
engine = create_engine("sqlite:///twitter.db", echo=False)

# The session we use to talk to the database
session = Session(engine)


# Base is the class all of our models will extend
class Base(DeclarativeBase):
    pass


def init_db():
    """
    Creates all of the tables. models must be imported first
    so that every class is registered on Base.metadata.
    """
    import models
    Base.metadata.create_all(engine)

    # Databases created before games had a start time need the column added.
    columns = [column["name"] for column in inspect(engine).get_columns("games")]
    if "time" not in columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE games ADD COLUMN time VARCHAR"))

    # Databases created before accounts had roles need the column added.
    columns = [column["name"] for column in inspect(engine).get_columns("schools")]
    if "role" not in columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE schools ADD COLUMN role VARCHAR NOT NULL DEFAULT 'user'"))
