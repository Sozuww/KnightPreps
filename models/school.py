"""
The file that holds the School class.
"""

from typing import Optional

from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class School(Base):
    __tablename__ = "schools"

    school_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    city: Mapped[str]
    username: Mapped[Optional[str]] = mapped_column(nullable=True)
    password: Mapped[Optional[str]] = mapped_column(nullable=True)
    role: Mapped[str] = mapped_column(default="user")

    # School has many Teams
    teams: Mapped[list["Team"]] = relationship(back_populates="school")

    def create_team(
        self,
        session,
        name: str,
        coaches: str,
        season: str,
        year: int,
        gender: str = "Coed",
        athlete_ids: Optional[list[int]] = None,
    ):
        """Adds a new sports team to the database that the user creates

        Args:
            session (Session): the database session
            name (str): name of the team
            coaches (str): name of the team's coach
            season (str): season the team plays in
            year (int): year the team plays in
            gender (str): team gender category
            athlete_ids (list[int], optional): athlete IDs to add to the roster

        Returns:
            Team: the team that was created
        """
        from models.team import Team

        school = session.get(type(self), self.school_id)
        if school is None:
            raise ValueError("School account does not exist.")

        # Only program managers/admins can create new teams.
        if (school.role or "user").lower() != "admin":
            raise ValueError("Only program managers (admin) can create a team.")

        return Team.create_team(
            session=session,
            school=school,
            name=name,
            coaches=coaches,
            season=season,
            year=year,
            gender=gender,
            athlete_ids=athlete_ids,
        )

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
