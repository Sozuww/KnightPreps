"""
The file that holds the Team class.
"""
from datetime import date as date_type, datetime
from typing import Optional, List, Dict, Any

from sqlalchemy import ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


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

    @staticmethod
    def add_game_schedule(session, team_id: int, date: str, location: str,
                          opponent: Optional[str] = None, time: Optional[str] = None):
        """Adds a future game or an event to the team's schedule

        Args:
            session (Session): the database session
            team_id (int): id of the team the game is for
            date (str): date of the game
            location (str): where the game is played
            opponent (str, optional): who the team is playing. Defaults to None.
            time (str, optional): start time in 24-hour HH:MM format. Defaults to None.

        Returns:
            Game: the game that was created
        """
        from models.game import Game

        # Check the team and every user-supplied value before changing the session.
        team = session.get(Team, team_id)
        if team is None:
            raise ValueError("Team does not exist.")
        if not date or not date.strip():
            raise ValueError("Date cannot be empty.")
        if not location or not location.strip():
            raise ValueError("Location cannot be empty.")
        try:
            # Parsing also rejects impossible calendar dates, not just malformed strings.
            date_type.fromisoformat(date.strip())
        except ValueError as error:
            raise ValueError("Date must use YYYY-MM-DD format.") from error
        time = Team._clean_time(time)

        # Build and persist the game once its inputs are valid.
        game = Game(
            team=team,
            date=date.strip(),
            time=time,
            location=location.strip(),
            opponent=opponent.strip() if opponent else None,
            score=None,
        )
        session.add(game)
        session.commit()
        return game

    @staticmethod
    def edit_game(session, game_id: int, date: str, location: str,
                  opponent: Optional[str] = None, time: Optional[str] = None):
        """Updates an existing game in a team's schedule.

        The start time is only changed when a new one is given.
        """
        from models.game import Game

        game = session.get(Game, game_id)
        if game is None:
            raise ValueError("Game does not exist.")
        if not date or not date.strip():
            raise ValueError("Date cannot be empty.")
        if not location or not location.strip():
            raise ValueError("Location cannot be empty.")
        try:
            date_type.fromisoformat(date.strip())
        except ValueError as error:
            raise ValueError("Date must use YYYY-MM-DD format.") from error
        time = Team._clean_time(time)

        game.date = date.strip()
        if time is not None:
            game.time = time
        game.location = location.strip()
        game.opponent = opponent.strip() if opponent else None
        session.commit()
        return game

    @staticmethod
    def delete_game(session, game_id: int):
        """Deletes an existing game from a team's schedule."""
        from models.game import Game

        game = session.get(Game, game_id)
        if game is None:
            raise ValueError("Game does not exist.")

        session.delete(game)
        session.commit()
        return game

    @staticmethod
    def _clean_time(time: Optional[str]) -> Optional[str]:
        """Validates a start time and returns it as HH:MM, or None if blank."""
        if not time or not time.strip():
            return None
        try:
            return datetime.strptime(time.strip(), "%H:%M").strftime("%H:%M")
        except ValueError as error:
            raise ValueError("Time must use 24-hour HH:MM format.") from error

    @staticmethod
    def view_schedule(session, team_id: int, today: Optional[date_type] = None):
        """Retrieves a team's upcoming schedule (read-only)

        Args:
            session (Session): the database session
            team_id (int): id of the team
            today (date, optional): the day the schedule starts from.
                Defaults to the current date.

        Returns:
            list[Game]: the team's games from today onward, soonest first
        """
        from models.game import Game

        team = session.get(Team, team_id)
        if team is None:
            raise ValueError("Team does not exist.")

        # Dates are stored as YYYY-MM-DD, so string order is date order.
        today = today or date_type.today()
        return session.query(Game).filter(
            Game.team_id == team_id,
            Game.date >= today.isoformat(),
        ).order_by(Game.date, Game.time).all()

    @staticmethod
    def enter_score(session, game_id: int, home_score: int, away_score: int):
        """Enter the final score or update it for an existing game"""
        from models.game import Game

        # Check if the game exists and validate score values.
        game = session.get(Game, game_id)
        if game is None:
            raise ValueError("Game does not exist.")
        if home_score < 0 or away_score < 0:
            raise ValueError("Scores cannot be negative.")

        # Store the score as a formatted string and persist the changes.
        game.score = f"{home_score} - {away_score}"
        session.commit()
        return game

    def view_scores(session, team_id: int, year: int):
        """Retrieve all of the scores for a given year

        Args:
            session (Session): the database session
            team_id (int): id of the team
            year (int): year of the scores

        Returns:
            list[Game]: the team's games that year
        """
        from models.game import Game

        # Validate that the team exists before querying.
        team = session.get(Team, team_id)
        if team is None:
            raise ValueError("Team does not exist.")

        # Query and return games matching the team ID and year prefix in the date.
        year_str = str(year)
        games = session.query(Game).filter(
            Game.team_id == team_id,
            Game.date.like(f"{year_str}%")
        ).all()
        return games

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

    @staticmethod
    def lookup_team_details(session, team_name: str, year: Optional[int] = None) -> List[Dict[str, Any]]:
        """Looks up teams case-insensitively by name, including teams without rosters yet.

        Args:
            session (Session): The database session.
            team_name (str): Name of the team to search for.
            year (int, optional): Optional year filter.

        Returns:
            list[dict]: A list of dictionaries containing team details, coaches, and roster.
        """
        # Case-insensitive search using func.lower()
        query = session.query(Team).filter(func.lower(Team.name) == team_name.strip().lower())

        if year is not None:
            query = query.filter(Team.year == year)

        teams = query.all()
        results = []

        for team in teams:
            # Retrieve roster via athlete_games relationship
            roster = [ag.athlete for ag in team.athlete_games]

            results.append({
                "team_id": team.team_id,
                "name": team.name,
                "coaches": team.coaches,
                "season": team.season,
                "year": team.year,
                "gender": team.gender,
                "roster": roster
            })

        return results

    
    @staticmethod
    def _validate_new_team_fields(
        name: str,
        coaches: str,
        season: str,
        year: int,
        gender: str,
    ) -> tuple[str, str, str, int, str]:
        # Make sure required text fields are non-empty strings.
        if not name or not name.strip():
            raise ValueError("Team/sport name cannot be empty.")
        if not coaches or not coaches.strip():
            raise ValueError("Coach name(s) cannot be empty.")
        if not season or not season.strip():
            raise ValueError("Season cannot be empty.")
        if not gender or not gender.strip():
            raise ValueError("Gender cannot be empty.")

        # Guard against booleans (which inherit from int) and validate the year range.
        if isinstance(year, bool) or not isinstance(year, int) or year < 1900 or year > 2100:
            raise ValueError("Year must be a valid four-digit year.")

        # Return trimmed strings and the validated year.
        return (
            name.strip(),
            coaches.strip(),
            season.strip(),
            year,
            gender.strip(),
        )

    @staticmethod
    def create_team(
        session,
        school,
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
            school (School): school the team belongs to
            name (str): name of the team
            coaches (str): name of the team's coach
            season (str): season the team plays in
            year (int): year the team plays in
            gender (str): team gender category
            athlete_ids (list[int], optional): athlete IDs to add to the roster

        Returns:
            Team: the team that was created
        """
        # Import athlete models locally to avoid circular import issues.
        from models.athlete import Athlete
        from models.athlete_game import AthleteGame

        # Ensure a valid school object was passed in.
        if school is None:
            raise ValueError("School cannot be None.")

        # Validate and clean the incoming team attributes.
        clean_name, clean_coaches, clean_season, clean_year, clean_gender = Team._validate_new_team_fields(
            name,
            coaches,
            season,
            year,
            gender,
        )

        # Check for an existing team with the same school, name, season, and year.
        existing = session.query(Team).filter(
            Team.school_id == school.school_id,
            func.lower(Team.name) == clean_name.lower(),
            func.lower(Team.season) == clean_season.lower(),
            Team.year == clean_year,
        ).first()
        if existing is not None:
            raise ValueError(f"{clean_name} ({clean_season} {clean_year}) already exists.")

        # Create the team and flush so team_id is generated before adding roster rows.
        team = Team(
            school=school,
            name=clean_name,
            coaches=clean_coaches,
            season=clean_season,
            year=clean_year,
            gender=clean_gender,
        )
        session.add(team)
        session.flush()

        # Link any provided existing athlete IDs, rolling back if an ID is invalid.
        for athlete_id in athlete_ids or []:
            athlete = session.get(Athlete, athlete_id)
            if athlete is None:
                session.rollback()
                raise ValueError(f"Athlete with ID {athlete_id} does not exist.")
            session.add(AthleteGame(athlete=athlete, team=team))

        # Commit the new team and roster links, then return the team.
        session.commit()
        return team

    def __repr__(self):
        return f"Team({self.team_id}, {self.name}, {self.season} {self.year})"
