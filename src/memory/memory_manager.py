
"""
MemoryManager — single interface to all three tiers.
Orchestrator and agents talk only to this class.
"""
from .ephemeral import EphemeralMemory
from .short_term import ShortTermMemory
from .long_term import LongTermMemory
from ..utils.config_loader import get_config

# Importance scores by data type (mirrors config.yaml)
IMPORTANCE = {
    "profile": 1.0,
    "financial_commitment": 0.9,
    "goal_update": 0.8,
    "purchase_decision": 0.7,
    "casual_conversation": 0.2,
}


class MemoryManager:
    """
    Three-tier memory:
    Tier 1 – Ephemeral  : within-turn scratch-pad (dict)
    Tier 2 – ShortTerm  : last 50 turns (deque, session)
    Tier 3 – LongTerm   : SQLite + ChromaDB (persistent)
    """

    def __init__(self):
        cfg = get_config()
        self.ephemeral  = EphemeralMemory()
        self.short_term = ShortTermMemory(cfg["memory"]["short_term_size"])
        self.long_term  = LongTermMemory(
            db_path=cfg["paths"]["db"],
            chroma_path=cfg["paths"]["chroma"],
            importance_threshold=cfg["memory"]["importance_threshold"],
        )

    def record_turn(self, user_input: str, response: str):
        """Append completed turn to short-term memory."""
        self.short_term.add("user", user_input)
        self.short_term.add("assistant", response)

    def persist(self, data_type: str, payload: dict) -> bool:
        """
        Write to long-term memory if importance passes threshold.
        Returns True if actually persisted.
        """
        importance = IMPORTANCE.get(data_type, 0.5)
        return self.long_term.store(data_type, payload, importance)

    def get_profile(self, user_id: str) -> dict | None:
        return self.long_term.get_profile(user_id)

    def recent_turns(self, n=6) -> list:
        return self.short_term.recent(n)

    def search_documents(self, query: str, n=3) -> list:
        return self.long_term.search_documents(query, n)

    def clear_session(self):
        """Logout: clear volatile tiers, preserve long-term."""
        self.ephemeral.clear()
        self.short_term.clear()
