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
