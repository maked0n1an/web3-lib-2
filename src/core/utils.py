import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Final, Literal

BASE_DIR: Final = Path(__file__).resolve().parent.parent.parent


@lru_cache(maxsize=32)
def load_json(path: Path):
    if not path.is_file():
        raise FileNotFoundError(f"ABI file not found at: {path}")

    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_file_tree(path: Path, pattern: Literal["*.json"] = "*.json"):
    """Loads all files with specified extension from a directory into a dictionary keyed by filename.

    Scans the given directory (non-recursively) for files with specified extension and maps each
    file's stem (name without the extension) to its parsed content.

    Example:
        Directory structure::

            abis/
            ├── erc20.json
            └── router.json

        Result::

            {
                "erc20": {...},
                "router": {...},
            }

    Args:
        path: Path to the directory containing files with specified extension.

    Returns:
        A mapping of filenames (without extension) to their parsed JSON objects.
    """
    data_dict: dict[str, Any] = {}
    for file_path in path.glob(pattern):
        data_dict[file_path.stem] = load_json(file_path)
    return data_dict
