"""Repository services used by the lab dashboard views."""
from __future__ import annotations

import os
import re
import threading
from pathlib import Path

from .apidoc import ApiDocs
from . import catalog
from .catalog import FRONTEND, ROOT
from .features import discover_lib_packages
from .links import Resolver
from .project_config import ConfigError, project_name
from .repo import Repo
from .site import ensure_site
from .wiki import Wiki


_YAML_UNSET = frozenset({"null", "none", "~", "true", "false"})


def _config_package(root: Path) -> str | None:
    """Import name from config.yml ``package:`` (None when unset / YAML null).

    Used only as a preferred primary for smoke/health when several packages exist;
    dashboard API discovery scans ``lib/src/`` and does not require this flag.
    """
    path = root / "config.yml"
    if not path.is_file():
        return None
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    match = re.search(r"(?m)^\s*package:\s*([A-Za-z_][A-Za-z0-9_]*)\s*$", text)
    if not match:
        return None
    name = match.group(1)
    if name.lower() in _YAML_UNSET:
        return None
    return name


def _apidoc_roots(root: Path, *, package: str | None = None,
                  package_dir: str | os.PathLike | None = None) -> list[tuple[str, Path]]:
    """Package roots for the API manual: explicit test override, else every ``lib/src`` package."""
    if package_dir is not None:
        name = package if package not in (None, "") else Path(package_dir).name
        if name in {"(none)", "null", "none"}:
            return []
        return [(name, Path(package_dir))]
    names = discover_lib_packages(root)
    if not names:
        return []
    preferred = package if package in names else None
    if preferred is None:
        preferred = _config_package(root)
    ordered = ([preferred] if preferred in names else []) + [name for name in names if name != preferred]
    return [(name, root / "lib" / "src" / name) for name in ordered]


class App:
    def __init__(self, root: str | os.PathLike | None = None, package: str | None = None,
                 package_dir: str | os.PathLike | None = None,
                 frontend: str | os.PathLike | None = None):
        root_path = Path(root or ROOT).resolve()
        catalog.ROOT = root_path
        self.repo = Repo(root_path)
        self.wiki = Wiki(self.repo)
        try:
            self.project_name = project_name(root_path)
        except ConfigError:
            self.project_name = None
        # Production scans every package under lib/src. ``package`` / ``package_dir`` are
        # test overrides (and ``package`` alone still allows find_spec when src is absent).
        roots = _apidoc_roots(root_path, package=package, package_dir=package_dir)
        if roots:
            self.apidocs = ApiDocs(roots=roots)
        elif package is not None and package_dir is None:
            self.apidocs = ApiDocs(package)
        else:
            self.apidocs = ApiDocs(roots=[])
        self.frontend = Path(frontend or FRONTEND).resolve()
        if self.frontend.is_dir():
            ensure_site(self.frontend / "site.json")

    @property
    def root(self):
        return self.repo.root

    def resolver(self):
        return Resolver(self)

    def warm(self) -> threading.Thread:
        """Build wiki / API / search indexes in the background."""

        def run() -> None:
            try:
                self.wiki.index()
                self.apidocs.index()
                from .semantic import schedule_index
                schedule_index(self)
            except Exception:  # noqa: BLE001 - warming is best effort
                pass

        thread = threading.Thread(target=run, name="dashboard-warm", daemon=True)
        thread.start()
        return thread
