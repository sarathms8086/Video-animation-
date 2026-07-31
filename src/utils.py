import json
from pathlib import Path
from typing import Any, Dict

def read_json(file_path: Path | str) -> Dict[str, Any]:
    """Reads and parses a JSON file.

    Args:
        file_path: Path to the JSON file.

    Returns:
        Dict[str, Any]: Parsed JSON data.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"JSON file not found at: {path}")
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)

def write_json(data: Dict[str, Any], file_path: Path | str, indent: int = 4) -> None:
    """Writes a dictionary to a JSON file.

    Args:
        data: Data dictionary to save.
        file_path: Target save path.
        indent: Indentation levels.
    """
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=indent, ensure_ascii=False)
