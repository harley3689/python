import os
from pathlib import Path
from ..core.plugins import register


@register("ls")
def list_dir(params):
    """List directory contents. Params: path"""
    path = params.get("path", ".")
    p = Path(path)
    if not p.exists():
        return f"not found: {p}"
    try:
        entries = []
        for entry in sorted(p.iterdir()):
            entries.append({
                "name": entry.name,
                "type": "dir" if entry.is_dir() else "file",
                "size": entry.stat().st_size if entry.is_file() else None,
            })
        return entries
    except Exception as exc:
        return f"ls error: {exc}"

