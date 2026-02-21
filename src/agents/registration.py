
"""
Registration Agent
Responsibility: collect user profile data and persist it.
Runs as a multi-step state machine (no LLM mid-registration).
"""
import hashlib
import uuid
from datetime import datetime
from .base import BaseAgent


# Fields collected in order
REQUIRED_FIELDS = [
    ("first_name", "What is your first name?"),
    ("last_name", "What is your last name?"),
    ("age", "How old are you?"),
    ("income", "What is your annual income (USD)?"),
    ("expenses", "What are your average monthly expenses (USD)?"),
    ("debt", "What is your total current debt (USD)? (Enter 0 if none)"),
    ("goals", "What are your top financial goals? (e.g. save $5000, pay off debt)"),
]


class RegistrationAgent(BaseAgent):
    """
    Drives user registration as a deterministic state machine.
    Stores collected data in self._pending until complete.
    No LLM is used — prevents infinite dialogue loops (HW2 failure).
    """

    def __init__(self):
        super().__init__("registration")
        self._active = False
        self._pending: dict = {}
        self._step = 0    # Index into REQUIRED_FIELDS

    def is_active(self) -> bool:
        return self._active

    def start(self) -> dict:
        """Begin registration session."""
        self._active = True
        self._pending = {}
        self._step = 0
        field, question = REQUIRED_FIELDS[0]
        return self._ok(f"Let's get you set up! {question}", action="collecting", field=field)

    def process(self, user_input: str, context: dict) -> dict:
        if not self._active:
            return self.start()

        # Store the answer to the current field
        field, _ = REQUIRED_FIELDS[self._step]
        self._pending[field] = self._parse(field, user_input.strip())
        self._step += 1

        # All fields collected → finalise
        if self._step >= len(REQUIRED_FIELDS):
            return self._finalise(context)

        # Ask next question
        next_field, next_question = REQUIRED_FIELDS[self._step]
        return self._ok(next_question, action="collecting", field=next_field,
                        progress=f"{self._step}/{len(REQUIRED_FIELDS)}")

    def reset(self):
        self._active = False
        self._pending = {}
        self._step = 0

    # ── Private ────────────────────────────────────────────────────────

    def _finalise(self, context: dict) -> dict:
        """Create user_id, hash password placeholder, return complete profile."""
        user_id = str(uuid.uuid4())[:8]
        profile = {
            "user_id": user_id,
            **self._pending,
            "created_at": datetime.now().isoformat(),
        }
        self.reset()
        return self._ok(
            f"Welcome, {profile['first_name']}! Your profile has been created. "
            f"Your User ID is: {user_id} — save this for future logins.",
            action="complete",
            data=profile,
            data_type="profile",   # tells orchestrator what to persist
        )

    def _parse(self, field: str, value: str):
        """Convert string inputs to appropriate Python types."""
        if field in ("age",):
            try: return int(value.replace(",",""))
            except: return value
        if field in ("income", "expenses", "debt"):
            try: return float(value.replace("$","").replace(",",""))
            except: return value
        if field == "goals":
            # Accept comma-separated or single goal
            return [g.strip() for g in value.split(",") if g.strip()]
        return value
