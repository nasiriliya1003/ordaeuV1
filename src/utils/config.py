"""
utils/config.py - Load configuration once and expose everywhere.
"""
import os
import yaml
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

_CONFIG_PATH = Path(__file__).parent.parent / "config" / "config.yaml"


def load_config() -> dict:
    """Load YAML config from /config/config.yaml."""
    with open(_CONFIG_PATH, "r") as f:
        return yaml.safe_load(f)


# Singleton so we don't reload on every import
CONFIG = load_config()


def get_api_key() -> str:
    """Retrieve API key from environment."""
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise EnvironmentError(
            "OPENAI_API_KEY not set. Copy .env.example to .env and fill in your key."
        )
    return key
