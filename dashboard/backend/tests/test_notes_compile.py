"""Notes compile contract: latexmk path, revision guard, PDF write."""
from __future__ import annotations

import shutil
from pathlib import Path

import pytest


@pytest.mark.skipif(shutil.which("latexmk") is None, reason="latexmk not installed")
def test_compile_note_writes_pdf(tmp_path, monkeypatch):
    from dashboard.backend import catalog, notes

    monkeypatch.setattr(catalog, "ROOT", tmp_path)
    project = tmp_path / "notes" / "Tiny"
    project.mkdir(parents=True)
    tex = project / "main.tex"
    tex.write_text(
        r"""\documentclass{article}
\begin{document}
Hello EM.
\end{document}
""",
        encoding="utf-8",
    )
    snap = notes.snapshot(tex)
    result = notes.compile_note("Tiny", snap["revision"])
    assert result["ok"] is True, result.get("log", "")[-2000:]
    pdf = project / "main.pdf"
    assert pdf.is_file()
    raw = pdf.read_bytes()
    assert raw.startswith(b"%PDF-")
    assert result["path"].endswith("Tiny/main.pdf")


def test_latexmk_pdf_mode_prefers_pdflatex(monkeypatch):
    from dashboard.backend import notes

    monkeypatch.setattr(notes, "_tex_binary", lambda name: "/usr/bin/pdflatex" if name == "pdflatex" else None)
    assert notes.latexmk_pdf_mode() == ("-pdf", "pdfLaTeX")
    monkeypatch.setattr(notes, "_tex_binary", lambda name: "/usr/bin/xelatex" if name == "xelatex" else None)
    assert notes.latexmk_pdf_mode() == ("-xelatex", "XeLaTeX")
    monkeypatch.setattr(notes, "_tex_binary", lambda name: None)
    with pytest.raises(ValueError, match="pdfLaTeX"):
        notes.latexmk_pdf_mode()


def test_compile_note_rejects_stale_revision(tmp_path, monkeypatch):
    from dashboard.backend import catalog, notes

    monkeypatch.setattr(catalog, "ROOT", tmp_path)
    project = tmp_path / "notes" / "Stale"
    project.mkdir(parents=True)
    (project / "main.tex").write_text(
        "\\documentclass{article}\\begin{document}x\\end{document}\n",
        encoding="utf-8",
    )
    with pytest.raises(notes.NoteConflict):
        notes.compile_note("Stale", "not-the-revision")


@pytest.mark.skipif(
    __import__("shutil").which("typst") is None
    and not __import__("pathlib").Path.home().joinpath(".local/bin/typst").is_file(),
    reason="typst not installed",
)
def test_compile_typst_note_writes_pdf(tmp_path, monkeypatch):
    from dashboard.backend import catalog, notes

    monkeypatch.setattr(catalog, "ROOT", tmp_path)
    project = tmp_path / "notes" / "TypTiny"
    project.mkdir(parents=True)
    typ = project / "main.typ"
    typ.write_text("= Hello\n\nTypst note.\n", encoding="utf-8")
    snap = notes.snapshot(typ)
    result = notes.compile_note("TypTiny", snap["revision"])
    assert result["ok"] is True, result.get("log", "")[-2000:]
    assert result.get("kind") == "typst"
    pdf = project / "main.pdf"
    assert pdf.is_file()
    assert pdf.read_bytes().startswith(b"%PDF-")


def test_source_path_prefers_tex_then_typ(tmp_path, monkeypatch):
    from dashboard.backend import catalog, notes

    monkeypatch.setattr(catalog, "ROOT", tmp_path)
    project = tmp_path / "notes" / "Order"
    project.mkdir(parents=True)
    (project / "main.typ").write_text("typ\n", encoding="utf-8")
    assert notes.source_path(project).name == "main.typ"
    (project / "main.tex").write_text("tex\n", encoding="utf-8")
    assert notes.source_path(project).name == "main.tex"
