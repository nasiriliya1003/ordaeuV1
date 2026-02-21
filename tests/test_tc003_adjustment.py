
"""TC003: Plan Adjustment on Overspending"""
from tests.test_cases import TEST_CASES

TC = TEST_CASES["TC003"]

def test_budget_adjustment(logged_in_orchestrator):
    response = logged_in_orchestrator.run(TC["turns"][0])
    lower = response.lower()
    assert any(w in lower for w in ("budget", "expense", "income", "plan", "month")), (
        f"Expected budget adjustment, got: {response}"
    )
