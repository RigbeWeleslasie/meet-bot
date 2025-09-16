
import yaml
from pathlib import Path

def load_config(path="config.yaml"):
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Config file {path} not found")
    return yaml.safe_load(p.read_text())
