
"""TC001: New User Onboarding"""
import pytest
from tests.test_cases import TEST_CASES

TC = TEST_CASES["TC001"]

def test_registration_completes(orchestrator):
    """Registration should complete in a single multi-turn flow."""
    responses = []
    for turn in TC["turns"]:
        response = orchestrator.run(turn)
        responses.append(response)

    # Final response should contain user ID
    final = responses[-1]
    assert "user id" in final.lower() or "welcome" in final.lower(), (
        f"Expected welcome message, got: {final}"
    )

def test_profile_persisted(orchestrator):
    """Profile data should be stored in long-term memory."""
    for turn in TC["turns"]:
        orchestrator.run(turn)

    # The orchestrator's user_id should no longer be 'guest'
    assert orchestrator.user_id != "guest", "User should be logged in after registration"
    profile = orchestrator.memory.get_profile(orchestrator.user_id)
    assert profile is not None, "Profile should be persisted to database"
    assert profile.get("first_name") == "Alex"
