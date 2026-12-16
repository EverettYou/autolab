"""Local source editing and reproducible PDF builds for the Notes projects."""
from hashlib import sha256
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
from tempfile import TemporaryDirectory
from threading import Lock
from time import monotonic

from . import catalog
from .catalog import FILE_LIMIT
from .storage import atomic_write

GRAPHICS = re.compile(r'(\\includegraphics\*?\s*(?:\[[^\]]*\]\s*)?\{)([^{}]+)(\})')
TYPST_IMAGE = re.compile(r'#image\s*\(\s*"([^"]+)"')
SOURCE_LIMIT = 1024 * 1024
ASSET_SUFFIXES = frozenset({'.bib', '.png', '.jpg', '.jpeg', '.pdf', '.svg', '.gif', '.webp'})
source_lock = Lock()
build_lock = Lock()


class NoteConflict(Exception):
    """The requested source revision no longer matches the working copy."""


def project_directory(note_id):
    notes = catalog.ROOT / 'notes'
    if (not note_id or Path(note_id).name != note_id or note_id.startswith('.')
            or '\\' in note_id or '\0' in note_id):
        raise FileNotFoundError(note_id)
    project = notes / note_id
    if not project.is_dir() or project.resolve() != project:
        raise FileNotFoundError(note_id)
    return project


def project_file(path):
    return path.is_file() and not path.is_symlink()


def source_path(folder):
    """Prefer main.tex, then main.typ, then legacy main.txt."""
    for name in ('main.tex', 'main.typ', 'main.txt'):
        path = folder / name
        if project_file(path):
            return path
    return None


def source_kind(source: Path | None) -> str | None:
    if source is None:
        return None
    suffix = source.suffix.lower()
    if suffix == '.typ':
        return 'typst'
    if suffix in {'.tex', '.txt'}:
        return 'latex'
    return None


def projects():
    result = []
    notes_root = catalog.ROOT / 'notes'
    if not notes_root.is_dir():
        return result
    for folder in sorted(notes_root.iterdir()):
        if not folder.is_dir() or folder.name.startswith('.') or folder.is_symlink():
            continue
        source = source_path(folder)
        pdf = folder / 'main.pdf'
        has_source, has_pdf = source is not None, project_file(pdf)
        if not (has_source or has_pdf):
            continue
        assets = [
            path.relative_to(catalog.ROOT).as_posix()
            for path in sorted([*folder.glob('*.bib'), *(folder / 'figures').glob('*'),
                                *folder.glob('*.png'), *folder.glob('*.svg')])
            if path.suffix.lower() in ASSET_SUFFIXES and project_file(path)
            and path.resolve().is_relative_to(folder) and path.name != 'main.pdf'
        ]
        result.append({'id': folder.name, 'title': folder.name,
                       'source': source.relative_to(catalog.ROOT).as_posix() if has_source else None,
                       'kind': source_kind(source),
                       'path': pdf.relative_to(catalog.ROOT).as_posix(), 'has_pdf': has_pdf, 'assets': assets})
    return result


def note_source(note_id):
    source = source_path(project_directory(note_id))
    if source is None:
        raise FileNotFoundError(note_id)
    return source


def snapshot(source):
    with source.open('rb') as stream:
        raw = stream.read(SOURCE_LIMIT + 1)
    if len(raw) > SOURCE_LIMIT:
        raise ValueError('Source file exceeds the editor limit.')
    return {'text': raw.decode('utf-8'), 'revision': sha256(raw).hexdigest()}


def read_note(note_id):
    return snapshot(note_source(note_id))


def save_note(note_id, text, revision):
    raw = text.encode('utf-8')
    if len(raw) > SOURCE_LIMIT:
        raise ValueError('Source file exceeds the editor limit.')
    with source_lock:
        source = note_source(note_id)
        current = snapshot(source)
        if current['revision'] != revision:
            raise NoteConflict('Source changed on disk. Your edits remain in the editor.')
        if text != current['text']:
            atomic_write(source, raw)
        return {'revision': sha256(raw).hexdigest()}


def _copy_asset(project: Path, rel: Path, build_dir: Path) -> None:
    if rel.is_absolute() or '..' in rel.parts or not rel.parts:
        raise ValueError('Asset paths must stay inside this note project.')
    asset = project / rel
    if not project_file(asset) or asset.resolve() != asset or not asset.resolve().is_relative_to(project.resolve()):
        raise FileNotFoundError(asset)
    if asset.stat().st_size > FILE_LIMIT:
        raise ValueError('A figure exceeds the dashboard build size limit.')
    target = build_dir / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(asset, target)


def prepare_latex_source(source, document, build_dir):
    project = source.parent
    for match in GRAPHICS.finditer(document):
        _copy_asset(project, Path(match[2].strip()), build_dir)
    for bib in project.glob('*.bib'):
        if project_file(bib) and bib.stat().st_size <= FILE_LIMIT:
            shutil.copy2(bib, build_dir / bib.name)
    (build_dir / 'main.tex').write_text(document, encoding='utf-8')
    return 'main.tex'


def prepare_typst_source(source, document, build_dir):
    """Stage Typst source plus referenced images / figures / bib files."""
    project = source.parent
    for match in TYPST_IMAGE.finditer(document):
        _copy_asset(project, Path(match[1].strip()), build_dir)
    figures = project / 'figures'
    if figures.is_dir() and not figures.is_symlink():
        for asset in figures.rglob('*'):
            if not project_file(asset):
                continue
            if asset.suffix.lower() not in ASSET_SUFFIXES:
                continue
            _copy_asset(project, asset.relative_to(project), build_dir)
    for pattern in ('*.bib', '*.png', '*.jpg', '*.jpeg', '*.svg', '*.gif', '*.webp'):
        for asset in project.glob(pattern):
            if project_file(asset) and asset.stat().st_size <= FILE_LIMIT and asset.name != 'main.pdf':
                shutil.copy2(asset, build_dir / asset.name)
    (build_dir / 'main.typ').write_text(document, encoding='utf-8')
    return 'main.typ'


def run_build(command, build_dir, cancel=None, *, env=None, timeout=90):
    env = {**os.environ, **(env or {})}
    with subprocess.Popen(command, cwd=build_dir, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, start_new_session=True) as job:
        deadline = monotonic() + timeout
        while True:
            try:
                raw, _ = job.communicate(timeout=0.25 if cancel is not None else timeout)
                break
            except subprocess.TimeoutExpired:
                if (cancel is not None and cancel.is_set()) or monotonic() >= deadline:
                    try:
                        os.killpg(job.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    job.communicate()
                    if cancel is not None and cancel.is_set():
                        raise BuildCancelled('Compilation stopped.') from None
                    raise ValueError('Compilation timed out.') from None
        return job.returncode, raw.decode('utf-8', errors='replace')[-16000:]


def run_latex(command, build_dir, cancel=None):
    env = {'openin_any': 'p', 'openout_any': 'p',
           'XDG_CACHE_HOME': str(build_dir / 'cache')}
    tex_bin = Path('/Library/TeX/texbin')
    if tex_bin.is_dir():
        env['PATH'] = str(tex_bin) + os.pathsep + os.environ.get('PATH', '')
    return run_build(command, build_dir, cancel, env=env)


class BuildCancelled(Exception):
    pass


def _find_typst() -> str | None:
    return shutil.which('typst') or (
        str(path) if (path := Path.home() / '.local' / 'bin' / 'typst').is_file() else None
    )


def _find_latexmk() -> str | None:
    engine = shutil.which('latexmk')
    if engine:
        return engine
    mac = Path('/Library/TeX/texbin/latexmk')
    return str(mac) if mac.is_file() else None


def _tex_binary(name: str) -> str | None:
    found = shutil.which(name)
    if found:
        return found
    mac = Path('/Library/TeX/texbin') / name
    return str(mac) if mac.is_file() else None


def latexmk_pdf_mode() -> tuple[str, str]:
    """Pick a latexmk PDF engine that is actually installed.

    Prefer pdfLaTeX (matches typical note Makefiles). Fall back to XeLaTeX / LuaLaTeX
    when pdfLaTeX is missing so machines with only those toolchains still compile.
    """
    if _tex_binary('pdflatex'):
        return '-pdf', 'pdfLaTeX'
    if _tex_binary('xelatex'):
        return '-xelatex', 'XeLaTeX'
    if _tex_binary('lualatex'):
        return '-lualatex', 'LuaLaTeX'
    raise ValueError(
        'Install latexmk plus pdfLaTeX, XeLaTeX, or LuaLaTeX to compile .tex notes locally.'
    )


def compile_note(note_id, revision, cancel=None):
    if not build_lock.acquire(blocking=False):
        raise NoteConflict('A note is already compiling. Try again when it finishes.')
    try:
        source = note_source(note_id)
        before = snapshot(source)
        if before['revision'] != revision:
            raise NoteConflict('Source changed on disk. Reload before compiling.')
        kind = source_kind(source)
        cache = source.parent / '.build'
        if cache.is_symlink():
            raise ValueError('The build directory cannot be a symlink.')
        cache.mkdir(exist_ok=True)
        with TemporaryDirectory(prefix='compile-', dir=cache) as temp:
            work = Path(temp)
            engine_label = 'Typst'
            if kind == 'typst':
                engine = _find_typst()
                if not engine:
                    raise ValueError('Install Typst (`typst` on PATH) to compile .typ notes.')
                name = prepare_typst_source(source, before['text'], work)
                code, log = run_build(
                    [engine, 'compile', '--root', str(work), name, 'main.pdf'],
                    work, cancel,
                )
            else:
                latexmk = _find_latexmk()
                if not latexmk:
                    raise ValueError('Install latexmk to compile notes locally.')
                mode, engine_label = latexmk_pdf_mode()
                name = prepare_latex_source(source, before['text'], work)
                code, log = run_latex([latexmk, '-norc', mode, '-latexoption=-no-shell-escape',
                                      '-interaction=nonstopmode', '-halt-on-error', '-file-line-error',
                                      '-latexoption=-synctex=1', name], work, cancel)
            atomic_write(cache / 'last-build.log', log.encode('utf-8'))
            candidate = work / 'main.pdf'
            if code or not candidate.is_file():
                return {'ok': False, 'log': log, 'engine': engine_label}
            if candidate.stat().st_size > FILE_LIMIT:
                return {'ok': False, 'log': log + '\nThe output exceeds the dashboard PDF size limit.',
                        'engine': engine_label}
            raw = candidate.read_bytes()
            if not (raw.startswith(b'%PDF-') and raw.rstrip().endswith(b'%%EOF')):
                return {'ok': False, 'log': log + '\nInvalid PDF output.', 'engine': engine_label}
            # Always publish as main.pdf next to the project entry source.
            target = source.parent / 'main.pdf'
            with source_lock:
                if cancel is not None and cancel.is_set():
                    raise BuildCancelled('Compilation stopped.')
                if snapshot(source)['revision'] != revision:
                    raise NoteConflict('Source changed during compilation. The previous PDF was kept.')
                if target.is_symlink():
                    raise ValueError('The PDF destination must be a regular project file.')
                atomic_write(target, raw)
                sync = work / 'main.synctex.gz'
                if kind == 'latex' and sync.is_file():
                    atomic_write(cache / 'main.synctex.gz', sync.read_bytes())
                    atomic_write(cache / 'synctex-revision', revision.encode())
            digest = sha256(raw).hexdigest()
            st = target.stat()
            return {
                'ok': True,
                'path': target.relative_to(catalog.ROOT).as_posix(),
                'log': log,
                'kind': kind,
                'engine': engine_label,
                'pdf_sha256': digest,
                'file_revision': sha256(
                    f'{st.st_mtime_ns}:{st.st_size}:{target.name}'.encode()
                ).hexdigest(),
            }
    finally:
        build_lock.release()
