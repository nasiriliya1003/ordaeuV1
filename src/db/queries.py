
"""
Database helper functions.
Thin wrappers around LongTermMemory's SQLite connection.
Avoids raw SQL scattered across the codebase.
"""
import hashlib
from ..memory.long_term import LongTermMemory
from ..utils.config_loader import get_config

_db: LongTermMemory | None = None

def _get_db() -> LongTermMemory:
    global _db
    if _db is None:
        cfg = get_config()["paths"]
        _db = LongTermMemory(db_path=cfg["db"], chroma_path=cfg["chroma"])
    return _db


def get_user_profile(user_id: str) -> dict | None:
    return _get_db().get_profile(user_id)


def save_user_profile(profile: dict) -> bool:
    return _get_db().store("profile", profile, importance=1.0)


def user_exists(user_id: str) -> bool:
    return _get_db().get_profile(user_id) is not None


def verify_login(user_id: str, password: str) -> bool:
    """
    Verify login. In production: compare hashed password.
    For this research prototype: simple stored hash comparison.
    """
    profile = get_user_profile(user_id)
    if not profile:
        return False
    # Check stored password hash if available, else allow any password for demo
    stored_hash = profile.get("password_hash")
    if stored_hash:
        return stored_hash == _hash_password(password)
    return True  # Demo mode


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()
