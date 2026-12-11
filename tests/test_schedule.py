from datetime import date

import pytest

from models import Game, Team


def test_add_game_schedule(db_session):
    team = db_session.query(Team).first()

    game = Team.add_game_schedule(
        db_session,
        team.team_id,
        "2027-01-15",
        "Away",
        "Carlmont",
    )

    assert db_session.get(Game, game.game_id) is game
    assert game.team_id == team.team_id
    assert game.date == "2027-01-15"
    assert game.location == "Away"
    assert game.opponent == "Carlmont"


def test_edit_game_schedule(db_session):
    team = db_session.query(Team).first()
    game = Team.add_game_schedule(
        db_session,
        team.team_id,
        "2027-01-15",
        "Home",
        "Carlmont",
    )

    updated = Team.edit_game(
        db_session,
        game.game_id,
        "2027-01-16",
        "Away",
        "San Mateo",
    )

    assert updated.date == "2027-01-16"
    assert updated.location == "Away"
    assert updated.opponent == "San Mateo"


def test_delete_game_schedule(db_session):
    team = db_session.query(Team).first()
    game = Team.add_game_schedule(
        db_session,
        team.team_id,
        "2027-01-15",
        "Home",
        "Carlmont",
    )
    game_id = game.game_id

    deleted = Team.delete_game(db_session, game_id)

    assert deleted.game_id == game_id
    assert db_session.get(Game, game_id) is None


@pytest.mark.parametrize(
    ("date", "location", "message"),
    [
        ("", "Home", "Date cannot be empty."),
        ("2027-01-15", "", "Location cannot be empty."),
        ("January 15", "Home", "Date must use YYYY-MM-DD format."),
    ],
)
def test_add_game_rejects_invalid_input(db_session, date, location, message):
    team = db_session.query(Team).first()

    with pytest.raises(ValueError, match=message):
        Team.add_game_schedule(db_session, team.team_id, date, location)


def test_add_game_rejects_unknown_team(db_session):
    with pytest.raises(ValueError, match="Team does not exist"):
        Team.add_game_schedule(db_session, 9999, "2027-01-15", "Home")


def test_view_schedule_shows_only_upcoming_games_in_order(db_session):
    team = db_session.query(Team).first()
    Team.add_game_schedule(db_session, team.team_id, "2027-01-10", "Home", "Past Opponent")
    later = Team.add_game_schedule(db_session, team.team_id, "2027-02-01", "Away", "Carlmont", "19:00")
    sooner = Team.add_game_schedule(db_session, team.team_id, "2027-01-15", "Home", "San Mateo")

    schedule = Team.view_schedule(db_session, team.team_id, today=date(2027, 1, 15))

    assert schedule == [sooner, later]
    assert schedule[1].opponent == "Carlmont"
    assert schedule[1].date == "2027-02-01"
    assert schedule[1].time == "19:00"
    assert schedule[1].location == "Away"
    assert schedule[0].time is None



def test_edit_game_changes_time_only_when_given(db_session):
    team = db_session.query(Team).first()
    game = Team.add_game_schedule(db_session, team.team_id, "2027-01-15", "Home", "Carlmont", "19:00")

    Team.edit_game(db_session, game.game_id, "2027-01-16", "Away", "Carlmont")
    assert game.time == "19:00"

    Team.edit_game(db_session, game.game_id, "2027-01-16", "Away", "Carlmont", "18:30")
    assert game.time == "18:30"


def test_deleted_game_leaves_the_schedule(db_session):
    team = db_session.query(Team).first()
    game = Team.add_game_schedule(db_session, team.team_id, "2027-01-15", "Home", "Carlmont")

    Team.delete_game(db_session, game.game_id)

    assert Team.view_schedule(db_session, team.team_id, today=date(2027, 1, 1)) == []


def test_edit_and_delete_reject_unknown_game(db_session):
    with pytest.raises(ValueError, match="Game does not exist"):
        Team.edit_game(db_session, 9999, "2027-01-15", "Home")
    with pytest.raises(ValueError, match="Game does not exist"):
        Team.delete_game(db_session, 9999)
