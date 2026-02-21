
from collections import deque

class ShortTermMemory:
    """Tier 2: Fixed-size deque of recent conversation turns."""
    def __init__(self, max_size=50):
        self._turns = deque(maxlen=max_size)

    def add(self, role: str, content: str):
        self._turns.append({"role": role, "content": content})

    def recent(self, n=6) -> list:
        turns = list(self._turns)
        return turns[-n:] if len(turns) > n else turns

    def all_turns(self) -> list:
        return list(self._turns)

    def clear(self):
        self._turns.clear()

    def __len__(self):
        return len(self._turns)
