"""
Code to fill the database with sample data.
Run once on an empty database: python seed.py

Data is Menlo School Varsity Football, 2025 and 2026 seasons,
taken from MaxPreps:
https://www.maxpreps.com/ca/atherton/menlo-school-knights/football/
"""

from database import init_db, session
from models import School, Team, Game, AthleteGame, Athlete

# Initialize our database
init_db()

# ---------- School ----------
menlo = School(
    name="Menlo School",
    city="Atherton",
    username="Menlo",
    password="knights",
)
session.add(menlo)

# ---------- Teams ----------
COACHES = "Todd Smith (Head Coach), Robert Lopez (Assistant Coach)"

football_2025 = Team(school=menlo, name="Varsity Football", coaches=COACHES,
                     season="Fall", year=2025, gender="Boys")
football_2026 = Team(school=menlo, name="Varsity Football", coaches=COACHES,
                     season="Fall", year=2026, gender="Boys")
session.add_all([football_2025, football_2026])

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

for team, games in [(football_2025, GAMES_2025), (football_2026, GAMES_2026)]:
    for date, opponent, location, score in games:
        session.add(Game(team=team, date=date, opponent=opponent,
                         location=location, score=score))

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

# One Athlete per person, even if they played both seasons.
# Their grade is from the most recent season they played.
athletes = {}
for team, roster in [(football_2025, ROSTER_2025), (football_2026, ROSTER_2026)]:
    for name, grade in roster:
        if name not in athletes:
            athletes[name] = Athlete(name=name, grade=grade, gender="M")
            session.add(athletes[name])
        athletes[name].grade = grade
        session.add(AthleteGame(athlete=athletes[name], team=team))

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
