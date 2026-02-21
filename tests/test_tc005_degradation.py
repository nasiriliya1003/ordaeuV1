
"""TC005: Graceful Degradation (RAG unavailable)"""
from src.orchestrator.loop import ORDAEUOrchestrator
from tests.test_cases import TEST_CASES

TC = TEST_CASES["TC005"]

def test_no_crash_without_rag():
    """System should respond even if RAG is disabled."""
    orc = ORDAEUOrchestrator()
    orc.retriever = None  # Disable RAG

    response = orc.run(TC["turns"][0])
    assert response, "Should return non-empty response even without RAG"
    assert len(response) > 10

def test_fallback_response():
    orc = ORDAEUOrchestrator()
    orc.retriever = None
    response = orc.run(TC["turns"][0])
    # Should not contain error stack traces
    assert "traceback" not in response.lower()
    assert "exception" not in response.lower()
