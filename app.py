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

    def main_menu(self, session):
        """This allows the user to see a summary of all of the different
        sports teams, and different functionality of the platform

        Args:
            session (Session): the database session

        Returns:
            list[Team]: all of the school's teams
        """
        pass


if __name__ == "__main__":
    init_db()
    app = App()
    app.main_menu(session)
