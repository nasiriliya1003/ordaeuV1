
"""
Corrective Actions — what to do when a trigger fires.
Each action modifies the shared state dict or returns an instruction.
"""
import time


def apply_adaptation(adaptation: dict, state: dict) -> dict:
    """
    Dispatch to the correct corrective action.
    Returns updated state.
    """
    action_type = adaptation["type"]

    if action_type == "query_expansion":
        return _query_expansion(state)
    elif action_type == "exponential_backoff":
        return _exponential_backoff(state)
    elif action_type == "simplification":
        return _simplification(state)
    elif action_type == "stricter_grounding":
        return _stricter_grounding(state)
    elif action_type == "clarification_request":
        return _clarification_request(state)
    return state


def _query_expansion(state: dict) -> dict:
    """Add synonyms/related terms to the retrieval query."""
    query = state.get("user_input", "")
    # Simple expansion: append key financial synonyms
    expansions = {
        "save": "save savings accumulate",
        "debt": "debt loan liability owe",
        "budget": "budget spending plan allocation",
        "invest": "invest investment portfolio return",
    }
    expanded = query
    for word, expansion in expansions.items():
        if word in query.lower():
            expanded += " " + expansion
            break
    state["expanded_query"] = expanded
    state["adaptation_applied"] = "query_expansion"
    return state


def _exponential_backoff(state: dict) -> dict:
    """Wait before retrying failed tool calls."""
    attempt = state.get("retry_attempt", 0)
    wait_seconds = min(2 ** attempt, 30)   # Cap at 30s
    time.sleep(wait_seconds)
    state["retry_attempt"] = attempt + 1
    state["adaptation_applied"] = "exponential_backoff"
    return state


def _simplification(state: dict) -> dict:
    """Break complex query into simpler sub-tasks."""
    state["simplified"] = True
    state["adaptation_applied"] = "simplification"
    state["system_instruction"] = (
        "The user's request is complex. Focus on the single most important "
        "actionable step and defer secondary tasks."
    )
    return state


def _stricter_grounding(state: dict) -> dict:
    """Force response to cite sources explicitly."""
    state["adaptation_applied"] = "stricter_grounding"
    state["system_instruction"] = (
        "Only state facts that are explicitly confirmed by retrieved documents. "
        "If unsure, say so clearly."
    )
    return state


def _clarification_request(state: dict) -> dict:
    """Signal that the orchestrator should ask the user for more detail."""
    state["adaptation_applied"] = "clarification_request"
    state["clarification_needed"] = True
    return state
