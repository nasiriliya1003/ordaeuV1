
"""TC004: Multi-Session Continuity"""
from tests.test_cases import TEST_CASES

TC = TEST_CASES["TC004"]

def test_goals_recalled(logged_in_orchestrator):
    response = logged_in_orchestrator.run(TC["turns"][0])
    lower = response.lower()
    assert any(w in lower for w in ("goal", "save", "5000", "health")), (
        f"Expected goals/health info, got: {response}"
    )
