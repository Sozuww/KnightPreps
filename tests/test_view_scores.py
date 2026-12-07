from models.team import Team
from models.game import Game


def test_view_scores_success(db_session):
    """Test retrieving game scores for a team in a specific year."""
    # Add a game schedule entry and assign a score to it.
    game = Team.add_game_schedule(
        db_session,
        team_id=1,
        date="2026-06-01",
        location="Home Court",
        opponent="Eagles"
    )
    game.score = "4 - 2"
    db_session.commit()

    # Retrieve scores for the team and verify the game appears with its score.
    scores = Team.view_scores(db_session, team_id=1, year=2026)
    assert len(scores) >= 1
    matching_game = next((g for g in scores if g.game_id == game.game_id), None)
    assert matching_game is not None
    assert matching_game.score == "4 - 2"


def test_view_scores_team_not_found(db_session):
    """Test that viewing scores for a non-existent team raises a ValueError."""
    # Attempt to view scores for a team ID that does not exist.
    try:
        Team.view_scores(db_session, team_id=9999, year=2026)
        assert False, "Expected ValueError for non-existent team"
    except ValueError as error:
        assert str(error) == "Team does not exist."