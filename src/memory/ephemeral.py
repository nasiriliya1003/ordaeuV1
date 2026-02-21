
class EphemeralMemory:
    """Tier 1: In-memory scratch-pad, cleared each turn."""
    def __init__(self): self._store = {}
    def set(self, k, v): self._store[k] = v
    def get(self, k, default=None): return self._store.get(k, default)
    def clear(self): self._store.clear()
    def snapshot(self): return dict(self._store)
