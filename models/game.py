"""
The file that holds the Game class.
"""

from typing import Optional

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class Game(Base):
    __tablename__ = "games"

    game_id: Mapped[int] = mapped_column(primary_key=True)
    team_id: Mapped[int] = mapped_column(ForeignKey("teams.team_id"))
    opponent: Mapped[Optional[str]]
    location: Mapped[str]
    date: Mapped[str]
    # Start time as 24-hour HH:MM; None until it is announced
    time: Mapped[Optional[str]]
    score: Mapped[Optional[str]]

    # Team plays many Games
    team: Mapped["Team"] = relationship(back_populates="games")

    def __repr__(self):
        return f"Game({self.game_id}, vs {self.opponent}, {self.date})"
