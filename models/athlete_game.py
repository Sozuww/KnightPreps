"""
The file that holds the AthleteGame class.
"""

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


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
