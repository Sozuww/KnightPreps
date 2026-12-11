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

    def manages(self, team):
        """Checks whether a team belongs to this account's school

        The admin and regular accounts of one school are separate rows,
        so teams are matched by school name and city rather than by ID.

        Args:
            team (Team): the team to check

        Returns:
            bool: True if the team belongs to the same school
        """
        owner = team.school
        return (
            owner.name.strip().lower() == self.name.strip().lower()
            and owner.city.strip().lower() == self.city.strip().lower()
        )

    def delete_team(self, session, team_id: int):
        """Removes a specific team from the school's records

        Args:
            session (Session): the database session
            team_id (int): id of the team to delete

        Returns:
            Team: the team that was deleted
        """
        from models.team import Team

        school = session.get(type(self), self.school_id)
        if school is None:
            raise ValueError("School account does not exist.")

        # Only program managers/admins can delete teams.
        if (school.role or "user").lower() != "admin":
            raise ValueError("Only program managers (admin) can delete a team.")

        team = session.get(Team, team_id)
        if team is None or not school.manages(team):
            raise ValueError("Team does not exist.")

        # Remove the team's games and roster links first so nothing points
        # at a missing team. The athletes themselves are kept.
        for game in list(team.games):
            session.delete(game)
        for link in list(team.athlete_games):
            session.delete(link)
        session.delete(team)
        session.commit()
        return team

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
