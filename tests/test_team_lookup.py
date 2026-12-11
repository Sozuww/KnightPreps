from models import School, Team

def test_lookup_team_case_insensitive(db_session):
    """Test that team lookup is case-insensitive ('varsity football' vs 'Varsity Football')."""
    results_lower = Team.lookup_team_details(db_session, "varsity football")
    results_upper = Team.lookup_team_details(db_session, "VARSITY FOOTBALL")
    
    assert len(results_lower) == 1
    assert len(results_upper) == 1
    assert results_lower[0]["name"] == "Varsity Football"
    assert results_lower[0]["coaches"] == "Todd Smith (Head Coach)"
    assert len(results_lower[0]["roster"]) == 1
    assert results_lower[0]["roster"][0].name == "Jordan Lee"

def test_lookup_team_with_year(db_session):
    """Test looking up a team filtering by year."""
    results = Team.lookup_team_details(db_session, "Varsity Football", year=2026)
    assert len(results) == 1
    assert results[0]["year"] == 2026

    # Non-existent year should return empty list
    results_missing = Team.lookup_team_details(db_session, "Varsity Football", year=2020)
    assert len(results_missing) == 0

def test_team_without_roster_is_included(db_session):
    """Test that teams without a roster yet are still returned with an empty roster."""
    empty_team = Team(
        school=db_session.query(School).first(),
        name="Empty Team",
        coaches="No Coach",
        season="Spring",
        year=2026,
        gender="Coed",
    )
    db_session.add(empty_team)
    db_session.commit()

    results = Team.lookup_team_details(db_session, "Empty Team")
    assert len(results) == 1
    assert results[0]["name"] == "Empty Team"
    assert results[0]["roster"] == []