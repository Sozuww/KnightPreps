"""
Code to fill the database with sample data.
Run with: python seed.py
Safe to run again: anything already in the database is left alone,
so re-running only adds what is missing.

Data is Menlo School, taken from MaxPreps:
- Varsity Football, 2025 and 2026 seasons
  https://www.maxpreps.com/ca/atherton/menlo-school-knights/football/
- Varsity Basketball (Boys and Girls), 2025-26 and 2026-27 seasons
  https://www.maxpreps.com/ca/atherton/menlo-school-knights/basketball/
  https://www.maxpreps.com/ca/atherton/menlo-school-knights/basketball/girls/

A basketball season spans two calendar years, so its team year is the
year the season starts in (the 2026-27 season is year 2026).
The 2026-27 basketball data was taken on 2026-12-10, mid-season:
games after that date have no score yet.
"""

from sqlalchemy import select

from database import init_db, session
from models import School, Team, Game, AthleteGame, Athlete

# Initialize our database
init_db()

# ---------- School ----------
menlo = session.scalars(select(School).where(School.name == "Menlo School")).first()
if menlo is None:
    menlo = School(
        name="Menlo School",
        city="Atherton",
        username="Menlo",
        password="knights",
    )
    session.add(menlo)

# ---------- Teams ----------
COACHES = "Todd Smith (Head Coach), Robert Lopez (Assistant Coach)"

BOYS_BB_COACHES = ("Keith Zalaski (Head Coach), Andre Pruitt (Assistant Coach), "
                   "Rich Forslund (Assistant Coach), Matthew Pierson (Assistant Coach)")
GIRLS_BB_COACHES = "Ryan Cooper (Head Coach)"


def get_or_create_team(name, coaches, season, year, gender):
    """Returns the matching Team, creating it if it is not in the database yet."""
    team = session.scalars(select(Team).where(
        Team.school == menlo, Team.name == name,
        Team.year == year, Team.gender == gender)).first()
    if team is None:
        team = Team(school=menlo, name=name, coaches=coaches,
                    season=season, year=year, gender=gender)
        session.add(team)
    return team


football_2025 = get_or_create_team("Varsity Football", COACHES, "Fall", 2025, "Boys")
football_2026 = get_or_create_team("Varsity Football", COACHES, "Fall", 2026, "Boys")
boys_bb_2025 = get_or_create_team("Varsity Basketball", BOYS_BB_COACHES, "Winter", 2025, "Boys")
boys_bb_2026 = get_or_create_team("Varsity Basketball", BOYS_BB_COACHES, "Winter", 2026, "Boys")
girls_bb_2025 = get_or_create_team("Varsity Basketball", GIRLS_BB_COACHES, "Winter", 2025, "Girls")
girls_bb_2026 = get_or_create_team("Varsity Basketball", GIRLS_BB_COACHES, "Winter", 2026, "Girls")

# ---------- Games ----------
# (date, opponent, location, score)  -- score is W/L then Menlo's points first
GAMES_2025 = [
    ("2025-08-30", "Hozho Academy", "Home", "W 60-0"),
    ("2025-09-06", "San Mateo", "Home", "W 42-28"),
    ("2025-09-12", "Branham", "Away", "W 35-0"),
    ("2025-09-19", "Mountain View", "Home", "W 48-10"),
    ("2025-09-26", "Northgate", "Away", "W 50-28"),
    ("2025-10-10", "Menlo-Atherton", "Away", "W 37-7"),
    ("2025-10-17", "Palo Alto", "Away", "W 49-6"),
    ("2025-10-25", "Los Gatos", "Home", "L 0-28"),
    ("2025-10-31", "Wilcox", "Away", "L 0-2"),
    ("2025-11-07", "Sacred Heart Prep", "Home", "W 21-6"),
    ("2025-11-15", "King's Academy", "Home", "W 17-7"),                    # playoff
    ("2025-11-21", "St. Ignatius College Preparatory", "Away", "L 6-42"),  # playoff
]

GAMES_2026 = [
    ("2026-08-29", "Carlmont", "Away", "L 7-25"),
    ("2026-09-04", "San Mateo", "Away", "L 10-42"),
    ("2026-09-12", "Castlemont", "Home", "W 62-6"),
    ("2026-09-19", "Redwood", "Home", "L 9-15"),
    ("2026-09-26", "Burlingame", "Home", "L 10-21"),
    ("2026-10-09", "Menlo-Atherton", "Home", "L 16-23 (OT)"),
    ("2026-10-16", "Wilcox", "Away", "L 7-28"),
    ("2026-10-23", "Los Gatos", "Away", "L 14-49"),
    ("2026-10-31", "King's Academy", "Home", "L 29-47"),
    ("2026-11-07", "Sacred Heart Prep", "Neutral", "L 7-20"),
]

# Basketball games also have a start time (24-hour HH:MM, None if not announced):
# (date, opponent, location, score, time)
# An opponent of None is a tournament game whose opponent is not set yet,
# and a score of None is a game that has not been played yet.
BOYS_BB_GAMES_2025 = [
    ("2025-11-29", "Jefferson", "Home", "W 62-59", "15:00"),
    ("2025-12-02", "Washington (Fremont)", "Away", "W 73-58", "15:00"),
    ("2025-12-05", "Stevenson", "Away", "W 75-27", "17:30"),
    ("2025-12-06", "Pacific Grove", "Away", "W 59-53", "15:00"),
    ("2025-12-09", "Los Gatos", "Away", "L 60-67", "19:00"),               # tournament
    ("2025-12-11", "Santa Teresa", "Home", "W 66-55", "19:00"),            # tournament
    ("2025-12-12", "Leland", "Home", "W 50-41", "17:30"),                  # tournament
    ("2025-12-19", "Half Moon Bay", "Away", "L 65-73", "19:00"),
    ("2025-12-26", "St. Bonaventure", "Home", "W 62-52", "18:00"),         # tournament
    ("2025-12-27", "Calabasas", "Home", "L 53-76", "16:30"),               # tournament
    ("2025-12-29", "Pilibos", "Home", "L 57-64", "15:00"),                 # tournament
    ("2025-12-30", "Milken", "Home", "W 45-44", "12:00"),                  # tournament
    ("2026-01-03", "Menlo-Atherton", "Home", "L 49-69", "19:30"),
    ("2026-01-13", "Harker", "Away", "W 81-50", "19:00"),
    ("2026-01-16", "Priory", "Away", "L 48-70", "17:30"),
    ("2026-01-20", "Sacred Heart Prep", "Home", "L 53-59 (OT)", "19:00"),
    ("2026-01-23", "King's Academy", "Away", "L 57-82", "19:30"),
    ("2026-01-27", "Pinewood", "Home", "W 55-48", "17:30"),
    ("2026-01-30", "Priory", "Home", "L 59-72", "19:00"),
    ("2026-02-06", "King's Academy", "Home", "L 68-78", "18:00"),
    ("2026-02-07", "International", "Away", "W 56-48", "17:00"),
    ("2026-02-10", "Eastside College Prep", "Away", "W 68-39", "17:00"),
    ("2026-02-13", "Sacred Heart Prep", "Away", "L 59-76", "19:30"),
    ("2026-02-17", "Crystal Springs Uplands", "Home", "W 71-53", "19:00"),
    ("2026-02-24", "Carmel", "Home", "W 58-49", "19:30"),                  # playoff
    ("2026-02-26", "Half Moon Bay", "Away", "L 59-83", "19:00"),           # playoff
]

BOYS_BB_GAMES_2026 = [
    ("2026-11-28", "Jefferson", "Home", "W 74-55", "14:00"),
    ("2026-12-01", "Summit Shasta", "Home", "W 67-50", "19:00"),
    ("2026-12-04", "Carmel", "Away", "L 54-58", "19:00"),
    ("2026-12-05", "Pacific Grove", "Away", "W 48-33", "15:00"),
    ("2026-12-08", "Leigh", "Home", "L 52-55", "17:30"),                   # tournament
    ("2026-12-10", None, "Away", None, None),                              # Los Gatos Tournament
    ("2026-12-10", "Leland", "Home", None, "15:30"),                       # tournament
    ("2026-12-11", None, "Away", None, None),                              # Los Gatos Tournament
    ("2026-12-12", "More", "Home", None, "12:00"),
    ("2026-12-19", "Menlo-Atherton", "Away", None, "15:00"),
    ("2026-12-21", "Half Moon Bay", "Home", None, "19:00"),
    ("2026-12-26", None, "Home", None, None),                              # St. Francis Tournament
    ("2026-12-28", None, "Home", None, None),                              # St. Francis Tournament
    ("2026-12-29", None, "Home", None, None),                              # St. Francis Tournament
    ("2026-12-30", None, "Home", None, None),                              # St. Francis Tournament
    ("2027-01-12", "Harker", "Home", None, "19:00"),
    ("2027-01-15", "Sacred Heart Prep", "Away", None, "19:00"),
    ("2027-01-19", "King's Academy", "Away", None, None),
    ("2027-01-22", "Priory", "Home", None, "18:30"),
    ("2027-01-26", "Pinewood", "Away", None, "17:30"),
    ("2027-01-29", "King's Academy", "Home", None, "18:00"),
    ("2027-02-05", "Priory", "Away", None, None),
    ("2027-02-09", "Crystal Springs Uplands", "Away", None, "18:30"),
    ("2027-02-12", "Sacred Heart Prep", "Home", None, None),
    ("2027-02-16", "Eastside College Prep", "Home", None, "17:30"),
]

GIRLS_BB_GAMES_2025 = [
    ("2025-11-29", "Fremont", "Away", "L 31-32", "13:30"),
    ("2025-12-02", "Leigh", "Home", "W 33-25", "18:30"),
    ("2025-12-03", "Santa Clara", "Home", "W 60-20", "17:30"),
    ("2025-12-05", "Design Tech", "Home", "W 71-21", "18:00"),
    ("2025-12-06", "Independence", "Home", "W 63-20", "15:00"),
    ("2025-12-09", "Seaside", "Home", "W 53-3", "18:30"),
    ("2025-12-10", "Palma", "Home", "W 23-20", "18:30"),
    ("2025-12-12", "Palo Alto", "Away", "W 45-38", "19:00"),
    ("2025-12-20", "Menlo-Atherton", "Home", "L 31-40", "11:00"),
    ("2026-01-07", "Summit Shasta", "Home", "W 54-17", "18:30"),
    ("2026-01-10", "Homestead", "Home", "W 46-44", "15:00"),
    ("2026-01-13", "Harker", "Away", "W 57-48", "17:30"),
    ("2026-01-16", "Notre Dame (Belmont)", "Home", "L 45-50", "17:30"),
    ("2026-01-19", "Lowell", "Home", "W 44-35", "11:00"),                  # tournament
    ("2026-01-20", "Priory", "Home", "L 15-55", "17:30"),
    ("2026-01-23", "Pinewood", "Away", "L 27-74", "17:00"),
    ("2026-01-26", "Silver Creek", "Home", "W 50-12", "18:30"),
    ("2026-01-27", "Notre Dame (San Jose)", "Away", "W 43-34", "18:30"),
    ("2026-01-30", "Harker", "Home", "W 36-15", "17:30"),
    ("2026-02-03", "Sacred Heart Prep", "Away", "L 46-54", "17:00"),
    ("2026-02-05", "Notre Dame (Belmont)", "Away", "L 28-38", "17:30"),
    ("2026-02-10", "Priory", "Away", "L 28-57", "17:00"),
    ("2026-02-13", "Pinewood", "Home", "L 34-62", "17:30"),
    ("2026-02-17", "Notre Dame (San Jose)", "Home", "W 41-35", "17:30"),
    ("2026-02-24", "King's Academy", "Home", "W 59-50", "18:00"),          # playoff
    ("2026-02-26", "Notre Dame (Belmont)", "Away", "L 31-39", "19:00"),    # playoff
]

GIRLS_BB_GAMES_2026 = [
    ("2026-12-02", "Saratoga", "Home", "W 49-31", "18:30"),
    ("2026-12-03", "Westmont", "Home", "W 46-37", "18:00"),
    ("2026-12-05", "Pacific Grove", "Home", "W 60-30", "14:00"),
    ("2026-12-08", "Stevenson", "Home", "W 51-46", "18:00"),
    ("2026-12-09", "Milpitas", "Home", "W 52-32", "19:00"),
    ("2026-12-12", "Evergreen Valley", "Home", None, "13:30"),
    ("2026-12-19", "Live Oak", "Home", None, "12:00"),
    ("2027-01-05", "Leland", "Away", None, "19:00"),
    ("2027-01-09", "Fremont", "Home", None, "16:00"),
    ("2027-01-12", "Priory", "Home", None, "17:30"),
    ("2027-01-15", "Notre Dame (San Jose)", "Away", None, "18:30"),
    ("2027-01-16", "Foothill", "Home", None, "14:30"),
    ("2027-01-18", "Summit Shasta", "Home", None, "13:30"),
    ("2027-01-19", "Pinewood", "Away", None, "17:00"),
    ("2027-01-22", "Sacred Heart Prep", "Away", None, "18:30"),
    ("2027-01-23", "Palma", "Home", None, "11:00"),
    ("2027-01-26", "Notre Dame (Belmont)", "Home", None, "17:30"),
    ("2027-01-29", "Priory", "Away", None, "17:30"),
    ("2027-02-05", "Notre Dame (San Jose)", "Away", None, None),
    ("2027-02-06", "Washington (San Francisco)", "Home", None, "15:00"),
    ("2027-02-09", "Pinewood", "Home", None, "17:00"),
    ("2027-02-12", "Sacred Heart Prep", "Home", None, "17:30"),
    ("2027-02-13", "Menlo-Atherton", "Away", None, "13:00"),
    ("2027-02-16", "Notre Dame (Belmont)", "Away", None, "17:30"),
]

ALL_GAMES = [
    (football_2025, GAMES_2025), (football_2026, GAMES_2026),
    (boys_bb_2025, BOYS_BB_GAMES_2025), (boys_bb_2026, BOYS_BB_GAMES_2026),
    (girls_bb_2025, GIRLS_BB_GAMES_2025), (girls_bb_2026, GIRLS_BB_GAMES_2026),
]

# Flush so teams that were just created have a team_id to look games up by.
session.flush()

for team, games in ALL_GAMES:
    # Skip games that are already saved, so re-running does not duplicate them.
    saved = {(game.date, game.opponent) for game in team.games}
    for date, opponent, location, score, *rest in games:
        if (date, opponent) in saved:
            continue
        time = rest[0] if rest else None
        session.add(Game(team=team, date=date, opponent=opponent,
                         location=location, score=score, time=time))

# ---------- Rosters ----------
# (name, grade that season)
ROSTER_2025 = [
    ("Reid Plamondon", 10), ("Trevor van der Pyl", 12), ("Jack Freehill", 12),
    ("Dylan O'Malley", 12), ("Merrick Ward", 11), ("Nathan Banatao", 11),
    ("JayAr Davis", 10), ("Jackson Flanagan", 12), ("Chase Brown", 10),
    ("Drew Housser", 10), ("Caleb Cohen", 11), ("Parker Smith", 11),
    ("Alex Vagelos", 10), ("Storm Longhenry", 9), ("Henry Husak", 9),
    ("Hudson Hinkie", 10), ("Coldri Rodriguez", 9), ("Chuck Wynn", 12),
    ("Henry Senkut", 11), ("Jack Pickett", 10), ("Hunter Moulds", 10),
    ("JP Dodd", 10), ("Deven Dholakia", 10), ("Ryan Perazzo", 9),
    ("Hunter Rye", 10), ("Robbie Geller", 10), ("Liam Widner", 10),
    ("Jacob Marks", 10), ("Will Farrell", 12), ("Caleb Nash", 10),
    ("Palmer Riley", 12), ("Cole McKenney", 12), ("Liam Pappalardo", 12),
    ("Zach Reynolds", 12), ("Charlie Auerbach", 11), ("Morgan Maletis", 11),
    ("George Magaña", 11), ("Liam Stemmle", 11), ("Jake Waldorf", 10),
    ("Henry Halsey", 10), ("Tyler Hinkie", 12), ("Carlos Lopez", 10),
    ("Asher Goudey", 11), ("Chase Riley", 9), ("Taggart Flanagan", 10),
    ("Grant Hubly", 10),
]

ROSTER_2026 = [
    ("JayAr Davis", 11), ("Nathan Banatao", 12), ("Parker Smith", 12),
    ("Alex Vagelos", 11), ("Merrick Ward", 12), ("Ryan Perazzo", 10),
    ("Drew Housser", 11), ("Caleb Cohen", 12), ("Grant Hubly", 11),
    ("Chase Brown", 11), ("Hudson Hinkie", 11), ("Teddy Shih", 12),
    ("Hunter Rye", 11), ("Jacob Marks", 11), ("Henry Senkut", 12),
    ("Alberto Perez-Jacome Kenna", 12), ("Taggart Flanagan", 11),
    ("Kiran Henderson", 11), ("Deven Dholakia", 11), ("JP Dodd", 11),
    ("Hunter Moulds", 11), ("Henry Husak", 10), ("Liam Widner", 11),
    ("Liam Stemmle", 12), ("Caleb Nash", 11), ("Chase Riley", 10),
    ("Morgan Maletis", 12), ("George Magaña", 12), ("Charlie Auerbach", 12),
    ("Robbie Geller", 11), ("Henry Halsey", 11), ("Jack Pickett", 11),
    ("Kurt Kohn", 11), ("Danny Stein", 11), ("Carlos Lopez", 11),
    ("Asher Goudey", 12),
]

BOYS_BB_ROSTER_2025 = [
    ("Evan Arcilla", 12), ("Maverick Desuasido", 12), ("JayAr Davis", 10),
    ("Ethan Love", 9), ("Cole Milotich", 11), ("Tres Onyejekwe", 10),
    ("Zander Deutch", 11), ("Aakarsh Mohan", 12), ("Ethan Zhao", 12),
    ("Kai Mawakana", 11), ("William Lenihan", 11), ("Calvin Barad", 12),
]

BOYS_BB_ROSTER_2026 = [
    ("JayAr Davis", 11), ("Connor Hou", 12), ("Rex Labatt", 10),
    ("Ethan Love", 10), ("Parker Smith", 12), ("Cole Milotich", 12),
    ("Teddy Shih", 12), ("Thadeus Weng", 11), ("Ryan Oh", 11),
    ("Kai Mawakana", 12), ("William Lenihan", 12), ("Matthew Majalya", 12),
]

GIRLS_BB_ROSTER_2025 = [
    ("Sophia Longinidis", 11), ("Ava Allen", 11), ("Maya Sharma", 11),
    ("Anika Shah", 10), ("Saanvi Upreti", 11), ("Annika Lecybil", 10),
    ("Maren Mulloy", 12), ("Lisi Mahe", 10), ("Baelyn Batory", 10),
    ("Sajni Gaitonde", 11), ("Elise Darling", 10), ("Sierra Wynn", 9),
]

GIRLS_BB_ROSTER_2026 = [
    ("Sophia Longinidis", 12), ("Ava Allen", 12), ("Sajni Gaitonde", 12),
    ("Amelie Tatad", 9), ("Anika Shah", 11), ("Grace Knowles", 11),
    ("Elise Darling", 11), ("Cass Paye", 10), ("Elizabeth Rowe", 10),
    ("Saanvi Upreti", 12), ("Lisi Mahe", 11), ("Baelyn Batory", 11),
    ("Noelle Tan", 9), ("Taj Brandon", 9), ("Sierra Wynn", 10),
]

# One Athlete per person, even if they played more than one season or sport.
# Their grade is from the most recent season they played, so the rosters
# are listed oldest season first.
ALL_ROSTERS = [
    (football_2025, ROSTER_2025, "M"),
    (boys_bb_2025, BOYS_BB_ROSTER_2025, "M"),
    (girls_bb_2025, GIRLS_BB_ROSTER_2025, "F"),
    (football_2026, ROSTER_2026, "M"),
    (boys_bb_2026, BOYS_BB_ROSTER_2026, "M"),
    (girls_bb_2026, GIRLS_BB_ROSTER_2026, "F"),
]

# Start from the athletes already saved, so re-running does not duplicate them.
athletes = {athlete.name: athlete for athlete in session.scalars(select(Athlete))}
for team, roster, gender in ALL_ROSTERS:
    on_team = {link.athlete_id for link in team.athlete_games}
    for name, grade in roster:
        if name not in athletes:
            athletes[name] = Athlete(name=name, grade=grade, gender=gender)
            session.add(athletes[name])
            session.flush()
        athletes[name].grade = grade
        if athletes[name].athlete_id not in on_team:
            session.add(AthleteGame(athlete=athletes[name], team=team))
            on_team.add(athletes[name].athlete_id)

# ---------- Schools (Admins / Program Managers) ----------
def get_or_create_school(
    session,
    name: str,
    city: str,
    username: str,
    password: str,
    role: str = "user",
) -> School:
    """Fetches an existing school by username or creates a new one."""
    existing = session.query(School).filter(School.username == username).first()
    if existing is not None:
        return existing
    school = School(
        name=name,
        city=city,
        username=username,
        password=password,
        role=role,
    )
    session.add(school)
    return school


menlo = get_or_create_school(
    session,
    name="Menlo School",
    city="Atherton",
    username="Menlo",
    password="knights",
    role="user",
)
menlo_admin = get_or_create_school(
    session,
    name="Menlo School",
    city="Atherton",
    username="MenloAdmin",
    password="admin_password",
    role="admin",
)

session.commit()
print("Database seeded!")
