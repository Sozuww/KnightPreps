"""
The file that holds the App class, which
runs the menus the user interacts with.
"""

from sqlalchemy import func

from database import init_db, session
from models import School, Team, Game, AthleteGame, Athlete


class App:

    def check_username(self, session, user_input: str):
        """Checks to see if they can log in to the school's account

        Args:
            session (Session): the database session
            user_input (str): the username the user typed in

        Returns:
            bool: True if the username exists
        """
        if not user_input or not user_input.strip():
            return False

        return session.query(School).filter(
            func.lower(School.username) == user_input.strip().lower()
        ).first() is not None

    def check_password(self, session, user_input_username: str, user_input_password: str):
        """Checks to see if the password matches the username that the user entered

        Args:
            session (Session): the database session
            user_input_username (str): the username the user typed in
            user_input_password (str): the password the user typed in

        Returns:
            bool: True if the password matches the username
        """
        if not user_input_username or not user_input_username.strip():
            return False
        if not user_input_password:
            return False

        school = session.query(School).filter(
            func.lower(School.username) == user_input_username.strip().lower()
        ).first()
        return school is not None and school.password == user_input_password

    def login(self, session, username: str, password: str):
        """Authenticates user inputs so that they can get into the school account

        Args:
            session (Session): the database session
            username (str): the school account's username
            password (str): the school account's password

        Returns:
            bool: True if the user is logged in
        """
        # Normalize optional and surrounding username input before validation.
        username = "" if username is None else username.strip()
        password = "" if password is None else password

        # Reject missing credentials before querying the database.
        if not username:
            print("Username cannot be empty.")
            return False
        if not password:
            print("Password cannot be empty.")
            return False

        # Use separate checks so username existence and password matching stay testable.
        if not self.check_username(session, username):
            print("Invalid username or password.")
            return False
        if not self.check_password(session, username, password):
            print("Invalid username or password.")
            return False

        school = session.query(School).filter(
            func.lower(School.username) == username.lower()
        ).first()
        # Store the authenticated school so manager actions know who is logged in.
        self.current_school = school
        print(f"Welcome, {school.username}!")
        return True

    def prompt_team_lookup(self, session):
        """CLI prompt for looking up a sports team by name and printing details."""
        print("\n--- Team Lookup ---")
        team_name = input("Enter team name (e.g., Varsity Football): ").strip()

        year_input = input("Enter year (optional, press Enter to skip): ").strip()
        year = int(year_input) if year_input.isdigit() else None

        # Call the backend query method on the Team class
        results = Team.lookup_team_details(session, team_name, year=year)

        if not results:
            print(f"\nNo teams found matching '{team_name}'.")
            return

        # Print team information, coaches, and roster
        for team_data in results:
            print(f"\n========================================")
            print(f" Team: {team_data['name']} ({team_data['season']} {team_data['year']})")
            print(f" Gender: {team_data['gender']} | Team ID: {team_data['team_id']}")
            print(f" Coaches: {team_data['coaches']}")
            print(f"----------------------------------------")
            print(f" Roster ({len(team_data['roster'])} players):")
            if not team_data['roster']:
                print("   (No players added yet)")
            else:
                for athlete in team_data['roster']:
                    print(f"   - {athlete.name} (Grade: {athlete.grade})")
            print(f"========================================")


    def prompt_view_scores(self, session):
        """CLI prompt to view game scores for a team in a specific year."""
        print("\n--- View Team Scores ---")
        try:
            # Gather team ID and year from user input.
            team_id = int(input("Team ID: ").strip())
            year = int(input("Year (e.g., 2026): ").strip())

            # Retrieve scores using the model method.
            games = Team.view_scores(session, team_id, year)

            if not games:
                print(f"\nNo games found for Team ID {team_id} in {year}.")
                return

            # Display the retrieved scores nicely.
            print(f"\nScores for Team ID {team_id} ({year}):")
            for game in games:
                score_display = game.score if game.score else "Score TBD"
                print(f"  - Date: {game.date} | vs {game.opponent or 'TBD'} | Location: {game.location} | Score: {score_display}")
        except (ValueError, TypeError) as e:
            print(f"Could not view scores. Error: {e}")


    def prompt_enter_score(self, session):
        """CLI prompt to view a team's games for a year and enter/update a score."""
        print("\n--- Enter Game Score ---")
        try:
            # Gather team ID and year to display matching games first.
            team_id = int(input("Team ID: ").strip())
            year = int(input("Year (e.g., 2026): ").strip())

            # Retrieve and display the team's games so the user can see the IDs.
            games = Team.view_scores(session, team_id, year)
            if not games:
                print(f"No games found for Team ID {team_id} in {year}.")
                return

            print(f"\nGames for Team ID {team_id} in {year}:")
            for game in games:
                current_score = game.score if game.score else "TBD"
                print(f"  [Game ID: {game.game_id}] Date: {game.date} | vs {game.opponent or 'TBD'} | Current Score: {current_score}")

            # Prompt for the specific game ID and the final scores.
            game_id = int(input("\nEnter the Game ID you want to update: ").strip())
            home_score = int(input("Home Score: ").strip())
            away_score = int(input("Away Score: ").strip())
            
            # Call backend validation and update methods.
            updated_game = Team.enter_score(session, game_id, home_score, away_score)
            print(f"Success! Score updated for Game ID {updated_game.game_id} (vs {updated_game.opponent or 'TBD'}): {updated_game.score}")
        except (ValueError, TypeError) as e:
            print(f"Could not enter score. Error: {e}")

    def prompt_add_team(self, session):
        """Prompts the user to create a new team for the logged-in school

        Args:
            session (Session): the database session

        Returns:
            Team: the team that was created, or None if creation failed
        """
        print("\n--- Add Team ---")
        try:
            # Ensure a program manager is logged in before creating a team.
            school = getattr(self, "current_school", None)
            if school is None:
                raise ValueError("You must be logged in as a program manager.")
            if (getattr(school, "role", "user") or "user").lower() != "admin":
                raise ValueError("Access denied: only program managers (admin) can add a team.")

            # Let the user choose between adding a specific year or creating a new sport/program.
            print("1. Add a team for a specific year")
            print("2. Create a new sport / program for a year")
            mode = input("Select mode (1 or 2): ").strip()
            if mode not in ("1", "2"):
                raise ValueError("Mode must be 1 or 2.")

            # Gather required team details and validate that year is a number.
            name = input("Sport / Team Name (e.g., Softball): ").strip()
            coaches = input("Coach Name(s): ").strip()
            season = input("Season (e.g., Spring): ").strip()
            year_raw = input("Year (YYYY): ").strip()
            if not year_raw.isdigit():
                raise ValueError("Year must be a valid number.")
            year = int(year_raw)

            # Allow defaults or pressing Enter to add roster players later.
            gender = input("Gender (press Enter for Coed): ").strip() or "Coed"
            roster_raw = input("Existing Athlete IDs comma-separated (press Enter to skip): ").strip()

            # Parse optional comma-separated athlete IDs into integers.
            athlete_ids = None
            if roster_raw:
                athlete_ids = []
                for token in roster_raw.split(","):
                    part = token.strip()
                    if not part.isdigit():
                        raise ValueError("Athlete IDs must be whole numbers.")
                    athlete_ids.append(int(part))

            # Create the team through the logged-in school and report the result.
            team = school.create_team(
                session=session,
                name=name,
                coaches=coaches,
                season=season,
                year=year,
                gender=gender,
                athlete_ids=athlete_ids,
            )
            print(f"Success! Added {team.name} ({team.season} {team.year}, ID: {team.team_id}).")
            return team
        except (ValueError, TypeError) as e:
            print(f"Could not add team. Error: {e}")
            return None


        
    def main_menu(self, session):
        """Main application loop."""
        while True:
            username = input("Username: ").strip()
            password = input("Password: ")
            if self.login(session, username, password):
                break

        while True:
            print("\n--- Menlo Sports App ---")
            print("1. Look up a team")
            print("2. Add game")
            print("3. Edit game")
            print("4. Delete game")
            print("5. Enter score")
            print("6. View scores")
            print("7. Add team")
            print("8. Exit")
            
            choice = input("Select an option (1-8): ").strip()
            
            if choice == "1":
                self.prompt_team_lookup(session)
            elif choice == "2":
                self.prompt_add_game(session)
            elif choice == "3":
                self.prompt_edit_game(session)
            elif choice == "4":
                self.prompt_delete_game(session)
            elif choice == "5":
                self.prompt_enter_score(session)
            elif choice == "6":
                self.prompt_view_scores(session)
            elif choice == "7":
                self.prompt_add_team(session)
            elif choice == "8":
                print("Goodbye!")
                break
            else:
                print("Invalid option. Please try again.")

if __name__ == "__main__":
    init_db()
    app = App()
    app.main_menu(session)
