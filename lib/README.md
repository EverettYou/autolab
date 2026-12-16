# Library

**Optional shared package(s)** — installable Python core for a consumer lab. Add
`lib/src/<package>/` via [`skills/promote-lib`](../skills/promote-lib/SKILL.md). The dashboard
API nav and venv editable install appear automatically when source exists under `lib/src/`
(no `features.lib` flag). `config.yml` → `package` is only the preferred smoke-import name when
several packages share `lib/`.

**This README** is the human floor contract. Code enters only through `promote-lib` (never copy
from `labs/` or `references/`).

## Role vs the rest of the repo

| Place | Holds |
| --- | --- |
| `lib/src/<package>/` | Reusable APIs (import `<package>`; several packages allowed) |
| `lib/tests/` | Flat unit tests for that package |
| `lib/artifacts/` | Optional MLOps records beside the package (registered models, measurements, alignment, boards) |
| `labs/<id>/` | Experiments, drivers, one-off scripts, training checkpoints |
| `references/<id>/` | Cited papers / upstream clones |
| `wiki/package/` | Narrative / API tutorial pages when lib has packages |
| `notes/<Project>/` | Optional manuscripts |

The dashboard API view reads docstrings live from every package under `lib/src/`. Package
narrative lives in the wiki, not as a second docs tree under `lib/`.

## Layout (when packages exist)

```text
lib/
├── README.md
├── pyproject.toml          # project name = import name; editable install into repo .venv
├── hatch_build.py          # optional build hook
├── src/
│   ├── <package>/          # one importable package (more siblings OK)
│   │   ├── __init__.py
│   │   └── …               # domain subpackages for that project
│   └── <other>/            # optional additional products
├── tests/                  # flat modules — does not mirror src/
│   └── test_<topic>.py
└── artifacts/              # optional — package-adjacent records (not importable)
    ├── models/             # registered reference weights + registry.json
    ├── measurements/       # per-setting performance rows
    ├── alignment/          # port-vs-source acceptance evidence
    └── benchmarks/         # decoder-vs-decoder boards
```

| Path | Holds |
| --- | --- |
| `src/<package>/` | Source only: reusable APIs. No data dumps, result trees, weights, lab drivers, notebooks |
| `tests/` | Flat `test_*.py`; `pytest lib/tests` runs them |
| `artifacts/` | Optional. Registered models, measurement ledgers, alignment, benchmark boards — sibling of `src/` / `tests/`. Training step checkpoints still stay in `labs/<id>/checkpoints/` |
| `pyproject.toml` | Metadata, deps, extras; Hatch `packages = ["src/<package>"]` |

`lib/` itself must **not** get an `__init__.py` (plain directory).

## What goes in `src/<package>/`

Each import root under `src/` is a package. Prefer setting `config.yml` → `package` to the
primary product name for venv smoke. Subpackages are stable domain nouns — not experiment folders.

**In:** library-grade modules via `promote-lib`; thin wrappers that expose a stable API over
mature third-party libs when that is the project’s design.

**Out:** `data/`, `apps/`, `viz/`, `scripts/`, `results/`, `figures/`; collected matrices,
checkpoints, or measurement dumps; lab drivers and one-off notebooks.

Bundled analytic constants may live only under an explicit in-package `_data/` when the
construction is defined in code. No legacy aliases: renames are hard (update call sites, delete
the old name).

## What goes in `tests/`

| Do | Don't |
| --- | --- |
| Add flat `test_<topic>.py` | Mirror `src/` as nested test packages |
| Cover public APIs needed for promotion | Import from `labs/` or `references/` |

```bash
uv pip install --python .venv/bin/python -e "lib[dev]"
.venv/bin/pytest lib/tests -q
```

## Template state

`src/` and `tests/` stay empty until the first promotion. Add `src/<package>/` when a consumer
needs a shared core; the dashboard API section appears as soon as that tree has source.

## vs other floors

| | `lib/` | `labs/<id>/` | `wiki/package/` |
| --- | --- | --- | --- |
| Purpose | Installable reusable APIs | One experiment | Narrative of the package |
| Entry | `promote-lib` | `create-lab` / organize-lab | `wiki-ingest` |
| Dashboard nav | Auto when `lib/src/<pkg>/` exists | always on | follows lib |
