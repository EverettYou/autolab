"""Dashboard optional sections from the filesystem — no config feature flags.

Notes and API appear when the corresponding floors have content; empty floors stay hidden.
``config.yml`` ``features.notes`` / ``features.lib`` are ignored (legacy).
"""
from __future__ import annotations

from pathlib import Path


def discover_lib_packages(root: Path) -> list[str]:
    """Import names under ``lib/src/<package>/`` (identifier dirs with Python source)."""
    src = root / "lib" / "src"
    if not src.is_dir():
        return []
    names: list[str] = []
    try:
        entries = sorted(src.iterdir(), key=lambda path: path.name.casefold())
    except OSError:
        return []
    for entry in entries:
        if not entry.is_dir() or entry.name.startswith(".") or entry.name == "__pycache__":
            continue
        if not entry.name.isidentifier():
            continue
        try:
            has_init = (entry / "__init__.py").is_file()
            has_py = has_init or any(path.suffix == ".py" for path in entry.iterdir() if path.is_file())
        except OSError:
            continue
        if has_py:
            names.append(entry.name)
    return names


def notes_projects_present(root: Path) -> bool:
    """True when ``notes/`` holds at least one project subdirectory (not only README)."""
    notes = root / "notes"
    if not notes.is_dir():
        return False
    try:
        return any(
            entry.is_dir() and not entry.name.startswith(".") and entry.name != "__pycache__"
            for entry in notes.iterdir()
        )
    except OSError:
        return False


def scan_features(root: Path) -> dict:
    """Nav flags derived only from on-disk content."""
    packages = discover_lib_packages(root)
    return {
        "notes": notes_projects_present(root),
        "lib": bool(packages),
        "threads": True,
        "packages": packages,
    }
