
"""
Base agent class.
All six ORDAEU agents inherit from this.
Enforces a single interface: process(input, context) -> dict
"""
from abc import ABC, abstractmethod


class BaseAgent(ABC):
    """
    Every agent:
    - Has a name and clear responsibility (single concern)
    - Receives structured input + context dict
    - Returns a structured result dict (never raw strings)
    """

    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def process(self, user_input: str, context: dict) -> dict:
        """
        Process input and return a result dict.
        Must always return: {"success": bool, "message": str, ...}
        """
        ...

    def _ok(self, message: str, **extra) -> dict:
        """Convenience: build a success result."""
        return {"success": True, "message": message, "agent": self.name, **extra}

    def _err(self, message: str, **extra) -> dict:
        """Convenience: build a failure result."""
        return {"success": False, "message": message, "agent": self.name, **extra}
