from __future__ import annotations

from pathlib import Path
from typing import Any

from platformdirs import user_data_dir


APP_NAME = "coolcli"


def _ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_data_dir() -> Path:
    base = Path(user_data_dir(APP_NAME, appauthor=False))
    return _ensure_dir(base)


def get_notes_dir() -> Path:
    notes_dir = get_data_dir() / "notes"
    return _ensure_dir(notes_dir)


def get_todos_file() -> Path:
    todos_file = get_data_dir() / "todos.json"
    if not todos_file.exists():
        todos_file.write_text("[]\n", encoding="utf-8")
    return todos_file
