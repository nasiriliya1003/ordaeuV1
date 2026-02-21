
"""
Authentication tools.
Thin wrappers used by RegistrationAgent and the orchestrator login flow.
"""
import hashlib
import uuid
from datetime import datetime


def create_user_id() -> str:
    """Generate a short, unique user ID."""
    return str(uuid.uuid4())[:8]


def hash_password(password: str) -> str:
    """SHA-256 hash of a plaintext password."""
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password: str, stored_hash: str) -> bool:
    """Compare a plaintext password against a stored hash."""
    return hash_password(password) == stored_hash


def build_profile(fields: dict) -> dict:
    """
    Finalise a collected profile dict by adding system fields.
    Called by RegistrationAgent once all fields are collected.
    """
    return {
        **fields,
        "user_id":    fields.get("user_id") or create_user_id(),
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
    }
