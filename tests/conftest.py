
"""
Pytest fixtures shared across all test files.
"""
import pytest
import sys
import os

# Make src importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

@pytest.fixture
def orchestrator():
    """Fresh ORDAEU orchestrator for each test."""
    from src.orchestrator.loop import ORDAEUOrchestrator
    return ORDAEUOrchestrator()

@pytest.fixture
def logged_in_orchestrator(orchestrator):
    """Orchestrator with a mock logged-in user."""
    from src.memory.long_term import LongTermMemory
    from src.utils.config_loader import get_config
    cfg = get_config()["paths"]

    # Seed a test profile
    db = LongTermMemory(cfg["db"], cfg["chroma"])
    db.store("profile", {
        "user_id": "test_user",
        "first_name": "Alex",
        "last_name": "Johnson",
        "age": 25,
        "income": 60000.0,
        "expenses": 3000.0,
        "debt": 15000.0,
        "goals": ["save $5000 in one year"],
        "preferences": {},
    }, importance=1.0)

    orchestrator.login("test_user")
    return orchestrator
