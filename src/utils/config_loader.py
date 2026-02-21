
"""Load and expose configuration from config.yaml."""
import yaml
from pathlib import Path

_cfg = None

def get_config() -> dict:
    global _cfg
    if _cfg is None:
        config_path = Path(__file__).parents[2] / "config" / "config.yaml"
        with open(config_path) as f:
            _cfg = yaml.safe_load(f)
    return _cfg
