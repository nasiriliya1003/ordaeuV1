
"""
Guardrail Agent
Responsibility: input validation, session integrity, injection prevention.
First line of defense — runs before every other agent.
"""
import re
from .base import BaseAgent


# Patterns that signal potential injection or abuse
INJECTION_PATTERNS = [
    r'ignore previous instructions',
    r'you are now',
    r'forget your rules',
    r'system prompt',
    r'<script',
    r'drop table',
    r'--.*select',
]


class GuardrailAgent(BaseAgent):
    """Validates inputs and enforces session rules."""

    def __init__(self):
        super().__init__("guardrail")
        self._authenticated: dict[str, str] = {}   # session_id → user_id

    def process(self, user_input: str, context: dict) -> dict:
        session_id = context.get("session_id", "")
        user_id    = context.get("user_id", "guest")

        # Check injection
        if self._is_injection(user_input):
            return self._err("Input blocked: potential injection detected.",
                             action="block", passed=False)

        # Require auth for financial operations
        if self._needs_auth(user_input) and user_id == "guest":
            return self._err(
                "Please log in to access personalised financial features.",
                action="authenticate", passed=False
            )

        return self._ok("Input passed validation.", passed=True)

    def authenticate_session(self, session_id: str, user_id: str):
        self._authenticated[session_id] = user_id

    def end_session(self, session_id: str):
        self._authenticated.pop(session_id, None)

    def _is_injection(self, text: str) -> bool:
        lower = text.lower()
        return any(re.search(p, lower) for p in INJECTION_PATTERNS)

    def _needs_auth(self, text: str) -> bool:
        auth_keywords = ["my plan", "my budget", "my debt", "my goal",
                         "my profile", "my account", "update my"]
        return any(k in text.lower() for k in auth_keywords)
