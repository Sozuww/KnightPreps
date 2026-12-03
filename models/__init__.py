"""
The folder that holds the schema/classes
that will be used to create objects
and connect to data tables.

Each class lives in its own file. They are all imported
here so the rest of the project can still write
`from models import School, Team, ...`
"""

from models.school import School
from models.team import Team
from models.game import Game
from models.athlete_game import AthleteGame
from models.athlete import Athlete
