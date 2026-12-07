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
            print(f"\nNo active teams found matching '{team_name}' with a valid roster.")
            return

        # Print team information, coaches, and roster
        for team_data in results:
            print(f"\n========================================")
            print(f" Team: {team_data['name']} ({team_data['season']} {team_data['year']})")
            print(f" Gender: {team_data['gender']} | Team ID: {team_data['team_id']}")
            print(f" Coaches: {team_data['coaches']}")
            print(f"----------------------------------------")
            print(f" Roster ({len(team_data['roster'])} players):")
            for athlete in team_data['roster']:
                print(f"   - {athlete.name} (Grade: {athlete.grade})")
            print(f"========================================")

    def prompt_add_game(self, session):
        """Create a future game for a team."""
        print("\n--- Add Game ---")
        try:
            team_id = int(input("Team ID: ").strip())
            date = input("Date (YYYY-MM-DD): ").strip()
            location = input("Location: ").strip()
            opponent = input("Opponent (optional): ").strip()
            game = Team.add_game_schedule(
                session,
                team_id,
                date,
                location,
                opponent or None,
            )
            print(f"Game added: {game.opponent or 'TBD'} on {game.date} at {game.location}.")
        except (ValueError, TypeError):
            print("Could not add game. Check the team ID and entered values.")

    def prompt_edit_game(self, session):
        """Edit an existing game."""
        print("\n--- Edit Game ---")
        try:
            game_id = int(input("Game ID: ").strip())
            date = input("Date (YYYY-MM-DD): ").strip()
            location = input("Location: ").strip()
            opponent = input("Opponent (optional): ").strip()
            game = Team.edit_game(
                session,
                game_id,
                date,
                location,
                opponent or None,
            )
            print(f"Game updated: {game.opponent or 'TBD'} on {game.date} at {game.location}.")
        except (ValueError, TypeError):
            print("Could not update game. Check the game ID and entered values.")

    def prompt_delete_game(self, session):
        """Delete an existing game."""
        print("\n--- Delete Game ---")
        try:
            game_id = int(input("Game ID: ").strip())
            game = Team.delete_game(session, game_id)
            print(f"Game deleted: {game.opponent or 'TBD'} on {game.date}.")
        except (ValueError, TypeError):
            print("Could not delete game. Check the game ID.")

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
            print("5. Exit")
            
            choice = input("Select an option (1-5): ").strip()
            
            if choice == "1":
                self.prompt_team_lookup(session)
            elif choice == "2":
                self.prompt_add_game(session)
            elif choice == "3":
                self.prompt_edit_game(session)
            elif choice == "4":
                self.prompt_delete_game(session)
            elif choice == "5":
                print("Goodbye!")
                break
            else:
                print("Invalid option. Please try again.")


if __name__ == "__main__":
    init_db()
    app = App()
    app.main_menu(session)
