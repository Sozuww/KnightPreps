"""
The file that holds the App class, which
runs the menus the user interacts with.
"""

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
        pass

    def check_password(self, session, user_input_username: str, user_input_password: str):
        """Checks to see if the password matches the username that the user entered

        Args:
            session (Session): the database session
            user_input_username (str): the username the user typed in
            user_input_password (str): the password the user typed in

        Returns:
            bool: True if the password matches the username
        """
        pass

    def login(self, session, username: str, password: str):
        """Authenticates user inputs so that they can get into the school account

        Args:
            session (Session): the database session
            username (str): the school account's username
            password (str): the school account's password

        Returns:
            bool: True if the user is logged in
        """
        pass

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

    def main_menu(self, session):
        """Main application loop."""
        while True:
            print("\n--- Menlo Sports App ---")
            print("1. Look up a team")
            print("2. Exit")
            
            choice = input("Select an option (1-2): ").strip()
            
            if choice == "1":
                self.prompt_team_lookup(session)
            elif choice == "2":
                print("Goodbye!")
                break
            else:
                print("Invalid option. Please try again.")


if __name__ == "__main__":
    init_db()
    app = App()
    app.main_menu(session)
