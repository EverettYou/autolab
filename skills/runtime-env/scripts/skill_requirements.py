#!/usr/bin/env python3
"""Check or install the per-skill ``skills/*/requirements.txt`` into the running interpreter.

Skills that import third-party packages (``pypdf`` for fetch-reference, ``pyyaml`` for the
wiki skills) declare them in their own ``requirements.txt``. ``setup_venv.sh`` installs them
when it builds the venv; ``run.sh`` calls ``--ensure`` so an older venv picks up a requirement
added by a later sync instead of failing at the first dashboard click.

Usage (run with the repo venv interpreter)::

    .venv/bin/python skills/runtime-env/scripts/skill_requirements.py --check   # exit 1 when missing
    .venv/bin/python skills/runtime-env/scripts/skill_requirements.py --ensure  # install missing
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
_NAME = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)")


def requirement_lines(root: Path = ROOT) -> list[tuple[Path, str]]:
    """Every requirement line from ``skills/*/requirements.txt`` (comments and options dropped)."""
    lines: list[tuple[Path, str]] = []
    for path in sorted((root / "skills").glob("*/requirements.txt")):
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.split("#", 1)[0].strip()
            if line and not line.startswith("-"):
                lines.append((path, line))
    return lines


def _satisfied(line: str) -> bool:
    try:
        from packaging.requirements import Requirement
    except ImportError:  # name-only check when packaging is unavailable
        match = _NAME.match(line)
        if not match:
            return True
        try:
            metadata.version(match.group(1))
        except metadata.PackageNotFoundError:
            return False
        return True
    req = Requirement(line)
    if req.marker is not None and not req.marker.evaluate():
        return True
    try:
        version = metadata.version(req.name)
    except metadata.PackageNotFoundError:
        return False
    return version in req.specifier if req.specifier else True


def missing(root: Path = ROOT) -> list[tuple[Path, str]]:
    seen: set[str] = set()
    out: list[tuple[Path, str]] = []
    for path, line in requirement_lines(root):
        if line in seen:
            continue
        seen.add(line)
        if not _satisfied(line):
            out.append((path, line))
    return out


def install(lines: list[str]) -> int:
    uv = shutil.which("uv")
    if uv:
        cmd = [uv, "pip", "install", "--python", sys.executable, *lines]
    else:
        cmd = [sys.executable, "-m", "pip", "install", *lines]
    print(f"[skill_requirements] {' '.join(cmd)}", flush=True)
    return subprocess.call(cmd)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="list unmet requirements; exit 1 if any")
    mode.add_argument("--ensure", action="store_true", help="install unmet requirements")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)

    unmet = missing(args.root.resolve())
    if not unmet:
        return 0
    for path, line in unmet:
        rel = path.relative_to(args.root.resolve()) if path.is_relative_to(args.root.resolve()) else path
        print(f"[skill_requirements] missing {line}  ({rel})", flush=True)
    if args.check:
        return 1
    if install([line for _, line in unmet]) != 0:
        return 1
    still = missing(args.root.resolve())
    for path, line in still:
        print(f"[skill_requirements] still missing {line}", file=sys.stderr)
    return 1 if still else 0


if __name__ == "__main__":
    raise SystemExit(main())
