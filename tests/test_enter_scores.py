import pytest
from models.team import Team


def test_enter_score_success(db_session):
    """Test successfully entering or updating a game score."""
    # Add a game schedule entry to test against.
    team = db_session.query(Team).first()
    game = Team.add_game_schedule(
        db_session,
        team_id=team.team_id,
        date="2026-05-15",
        location="Home Court",
        opponent="Rivals"
    )

    # Enter a valid score and verify it saves correctly.
    updated_game = Team.enter_score(db_session, game.game_id, 75, 68)
    assert updated_game.score == "75 - 68"


def test_enter_score_negative_values(db_session):
    """Test that negative scores raise a ValueError."""
    # Create a game entry.
    team = db_session.query(Team).first()
    game = Team.add_game_schedule(
        db_session,
        team_id=team.team_id,
        date="2026-05-16",
        location="Away Court",
        opponent="Lions"
    )

    # Attempt to enter a negative score and verify ValueError is raised.
    with pytest.raises(ValueError, match="Scores cannot be negative."):
        Team.enter_score(db_session, game.game_id, -5, 10)


def test_enter_score_invalid_game_id(db_session):
    """Test that entering a score for a non-existent game ID raises a ValueError."""
    # Attempt to update a game ID that does not exist.
    with pytest.raises(ValueError, match="Game does not exist."):
        Team.enter_score(db_session, 99999, 21, 14)