"""Optional Notes / API nav follows filesystem presence, not config feature flags."""
from __future__ import annotations

from dashboard.backend.app import App
from dashboard.backend.features import discover_lib_packages, notes_projects_present, scan_features


def test_empty_floors_hide_optional_nav(tmp_path):
    root = tmp_path / "lab"
    (root / "notes").mkdir(parents=True)
    (root / "notes" / "README.md").write_text("# Notes\n", encoding="utf-8")
    (root / "lib" / "src").mkdir(parents=True)
    (root / "config.yml").write_text(
        "name: demo\nfeatures:\n  notes: true\n  lib: true\npackage: ghost\n",
        encoding="utf-8",
    )
    flags = scan_features(root)
    assert flags["notes"] is False
    assert flags["lib"] is False
    assert flags["packages"] == []


def test_stale_features_false_does_not_hide_content(tmp_path, serve_root):
    root = tmp_path / "lab"
    project = root / "notes" / "Paper-One"
    project.mkdir(parents=True)
    (project / "main.pdf").write_bytes(b"%PDF-1.4\n")
    pkg = root / "lib" / "src" / "demo"
    pkg.mkdir(parents=True)
    (pkg / "__init__.py").write_text('"""demo package."""\n', encoding="utf-8")
    (root / "config.yml").write_text(
        "name: demo\nfeatures:\n  notes: false\n  lib: false\npackage: other\n",
        encoding="utf-8",
    )
    app = App(root)
    client = serve_root(root, app=app)
    flags = client.get_json("/api/features")
    assert flags["notes"] is True
    assert flags["lib"] is True
    assert flags["packages"] == ["demo"]
    tree = client.get_json("/api/apidocs")
    assert tree["available"] is True
    assert tree["packages"] == ["demo"]
    assert any(mod["name"] == "demo" for mod in tree["modules"])


def test_multi_package_api_tree(tmp_path):
    root = tmp_path / "lab"
    for name in ("alpha", "beta"):
        pkg = root / "lib" / "src" / name
        pkg.mkdir(parents=True)
        (pkg / "__init__.py").write_text(f'"""{name} package."""\n', encoding="utf-8")
        (pkg / "core.py").write_text(f'"""{name} core."""\n\ndef run():\n    return "{name}"\n', encoding="utf-8")
    (root / "config.yml").write_text("name: multi\npackage: beta\n", encoding="utf-8")
    assert discover_lib_packages(root) == ["alpha", "beta"]
    assert notes_projects_present(root) is False
    app = App(root)
    tree = app.apidocs.tree(False, root)
    assert tree["available"] is True
    assert tree["packages"] == ["beta", "alpha"]  # preferred package first
    names = {mod["name"] for mod in tree["modules"]}
    assert {"alpha", "alpha.core", "beta", "beta.core"} <= names
    beta = app.apidocs.module("beta.core", False, root)
    assert beta is not None
    assert any(fn["name"] == "run" for fn in beta["functions"])
