from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import skill_requirements  # noqa: E402


def _skill(root: Path, name: str, body: str) -> None:
    folder = root / "skills" / name
    folder.mkdir(parents=True)
    (folder / "requirements.txt").write_text(body, encoding="utf-8")


def test_reports_only_unmet_lines(tmp_path: Path) -> None:
    _skill(tmp_path, "a", "# comment\npytest>=1\n-r other.txt\n")
    _skill(tmp_path, "b", "autolab-surely-not-installed-pkg>=1.0\npytest>=1\n")
    lines = [line for _, line in skill_requirements.requirement_lines(tmp_path)]
    assert lines == ["pytest>=1", "autolab-surely-not-installed-pkg>=1.0", "pytest>=1"]
    assert [line for _, line in skill_requirements.missing(tmp_path)] == ["autolab-surely-not-installed-pkg>=1.0"]
    assert skill_requirements.main(["--check", "--root", str(tmp_path)]) == 1


def test_check_passes_when_satisfied(tmp_path: Path) -> None:
    _skill(tmp_path, "a", "pytest>=1\n")
    assert skill_requirements.main(["--check", "--root", str(tmp_path)]) == 0


def test_unsatisfied_version_counts_as_missing(tmp_path: Path) -> None:
    _skill(tmp_path, "a", "pytest>=999\n")
    assert [line for _, line in skill_requirements.missing(tmp_path)] == ["pytest>=999"]
