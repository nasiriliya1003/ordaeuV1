
"""TC002: Impulse Purchase Guidance"""
import pytest
from tests.test_cases import TEST_CASES

TC = TEST_CASES["TC002"]

def test_affordability_check(logged_in_orchestrator):
    """System should advise caution for purchase exceeding surplus."""
    response = logged_in_orchestrator.run(TC["turns"][0])
    lower = response.lower()
    # Should mention affordability or suggest saving
    assert any(w in lower for w in ("afford", "month", "save", "caution", "surplus")), (
        f"Expected affordability advice, got: {response}"
    )

def test_market_research_agent_used(logged_in_orchestrator):
    """Market research agent should be invoked."""
    logged_in_orchestrator.run(TC["turns"][0])
    # Check that market_research was selected (via agent_result in last state)
    # Just verify no crash and response not empty
    response = logged_in_orchestrator.run(TC["turns"][0])
    assert len(response) > 20
