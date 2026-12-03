"""
The file that holds the Athlete class.
"""

from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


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
