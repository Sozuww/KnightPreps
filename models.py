"""
The file that holds the schema/classes
that will be used to create objects
and connect to data tables.
"""

from typing import Optional

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class School(Base):
    __tablename__ = "schools"

    school_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    city: Mapped[str]

    # School has many Teams
    teams: Mapped[list["Team"]] = relationship(back_populates="school")

    def create_team(self, session, name: str, coach: str, season: str, year: int):
        """Adds a new sports team to the database that the user creates

        Args:
            session (Session): the database session
            name (str): name of the team
            coach (str): name of the team's coach
            season (str): season the team plays in
            year (int): year the team plays in

        Returns:
            Team: the team that was created
        """
        pass

    def delete_team(self, session, team_id: int):
        """Removes a specific team from the school's records

        Args:
            session (Session): the database session
            team_id (int): id of the team to delete

        Returns:
            Team: the team that was deleted
        """
        pass

    def search_for_player(self, session, athlete_name: str):
        """Returns a specific player and what teams they played for

        Args:
            session (Session): the database session
            athlete_name (str): name of the athlete to search for

        Returns:
            Athlete: the athlete that was found
        """
        pass

    def __repr__(self):
        return f"School({self.school_id}, {self.name}, {self.city})"


class Team(Base):
    __tablename__ = "teams"

    team_id: Mapped[int] = mapped_column(primary_key=True)
    school_id: Mapped[int] = mapped_column(ForeignKey("schools.school_id"))
    name: Mapped[str]
    coaches: Mapped[str]
    season: Mapped[str]
    year: Mapped[int]
    gender: Mapped[str]

    # School has many Teams
    school: Mapped["School"] = relationship(back_populates="teams")
    # Team plays many Games
    games: Mapped[list["Game"]] = relationship(back_populates="team")
    # Team has many AthleteGames
    athlete_games: Mapped[list["AthleteGame"]] = relationship(back_populates="team")

    def add_game_schedule(session, team_id: int, date: str, location: str, opponent: Optional[str] = None):
        """Adds a future game or an event to the team's schedule

        Args:
            session (Session): the database session
            team_id (int): id of the team the game is for
            date (str): date of the game
            location (str): where the game is played
            opponent (str, optional): who the team is playing. Defaults to None.

        Returns:
            Game: the game that was created
        """
        pass

    def view_schedule(session, team_id: int, year: int):
        """Retrieves the schedule for a team for a given year

        Args:
            session (Session): the database session
            team_id (int): id of the team
            year (int): year of the schedule

        Returns:
            list[Game]: the games on the team's schedule that year
        """
        pass

    def enter_score(session, game_id: int, home_score: int, away_score: int):
        """Enter the final score or update it

        Args:
            session (Session): the database session
            game_id (int): id of the game
            home_score (int): points scored by the home team
            away_score (int): points scored by the away team

        Returns:
            Game: the game that was updated
        """
        pass

    def view_scores(session, team_id: int, year: int):
        """Retrieve all of the scores for a given year

        Args:
            session (Session): the database session
            team_id (int): id of the team
            year (int): year of the scores

        Returns:
            list[Game]: the team's games that year
        """
        pass

    def add_player(session, team_id: int, year: int, athlete_id: Optional[int] = None):
        """Adds a player to a team for a specific year

        Args:
            session (Session): the database session
            team_id (int): id of the team
            year (int): year the player is on the team
            athlete_id (int, optional): id of the athlete, if the
                player already exists. Defaults to None.

        Returns:
            AthleteGame: the player's spot on the team
        """
        pass

    def view_roster(session, team_id: int, year: int):
        """Look at all of the players within a roster for a specific year

        Args:
            session (Session): the database session
            team_id (int): id of the team
            year (int): year of the roster

        Returns:
            list[Athlete]: the athletes on the roster
        """
        pass

    def __repr__(self):
        return f"Team({self.team_id}, {self.name}, {self.season} {self.year})"


class Game(Base):
    __tablename__ = "games"

    game_id: Mapped[int] = mapped_column(primary_key=True)
    team_id: Mapped[int] = mapped_column(ForeignKey("teams.team_id"))
    opponent: Mapped[Optional[str]]
    location: Mapped[str]
    date: Mapped[str]
    score: Mapped[Optional[str]]

    # Team plays many Games
    team: Mapped["Team"] = relationship(back_populates="games")

    def __repr__(self):
        return f"Game({self.game_id}, vs {self.opponent}, {self.date})"


class AthleteGame(Base):
    """Connects an Athlete to a Team they play for."""

    __tablename__ = "athlete_games"

    athlete_id: Mapped[int] = mapped_column(ForeignKey("athletes.athlete_id"), primary_key=True)
    team_id: Mapped[int] = mapped_column(ForeignKey("teams.team_id"), primary_key=True)

    # Athlete plays for many AthleteGames
    athlete: Mapped["Athlete"] = relationship(back_populates="athlete_games")
    # Team has many AthleteGames
    team: Mapped["Team"] = relationship(back_populates="athlete_games")

    def __repr__(self):
        return f"AthleteGame(athlete {self.athlete_id}, team {self.team_id})"


class Athlete(Base):
    __tablename__ = "athletes"

    athlete_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    grade: Mapped[int]
    gender: Mapped[str]

    # Athlete plays for many AthleteGames
    athlete_games: Mapped[list["AthleteGame"]] = relationship(back_populates="athlete")

    def create_player(session, name: str, student_id: str):
        """Creates a new and unique student athlete profile to the database

        Args:
            session (Session): the database session
            name (str): name of the athlete
            student_id (str): the athlete's student id

        Returns:
            Athlete: the athlete that was created
        """
        pass

    def enter_player_stats(session, athlete_id: int, game_id: int, stats: dict):
        """Records a specific player's stats for a game

        Args:
            session (Session): the database session
            athlete_id (int): id of the athlete
            game_id (int): id of the game
            stats (dict): the stats to record
        """
        pass

    def view_player_stats(session, athlete_id: int):
        """Retrieves all of the statistics for a player, both career and game

        Args:
            session (Session): the database session
            athlete_id (int): id of the athlete

        Returns:
            dict: the athlete's stats
        """
        pass

    def __repr__(self):
        return f"Athlete({self.athlete_id}, {self.name}, grade {self.grade})"
