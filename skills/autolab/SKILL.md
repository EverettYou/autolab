---
name: autolab
description: AutoLab template administration — scaffold a new consumer lab from this repository, or sync OS files (skills, dashboard, …) into an existing consumer. Never present in consumer labs.
usage: Use only inside the AutoLab template repo to create a consumer lab or sync OS files into one; never leave this skill in a consumer checkout.
---

# autolab (template only)

This skill is why the AutoLab repository exists. It lives **only here** and is the admin surface for:

1. **Creating** a new lab project from this template (`create_project.py`)
2. **Syncing** sync-zone files into a consumer lab (`sync_apply.py`)

Consumer labs must **not** contain this skill. `create_project` strips it from the new tree; `sync_apply` never copies it and deletes it if found on the consumer.

## When to use

- You are working **in AutoLab** and need a new domain lab.
- You are releasing / bumping AutoLab and need to push `skills/` + `dashboard/` (and agreed OS files) into a consumer via PR.

Do **not** use this skill inside a consumer lab checkout as a resident procedure—those repos consume the OS; they do not own the template.

## Create a project

### Before creating (interview — do not invent)

Do **not** run `create_project.py` until the researcher has answered the required items
below (or already stated them clearly in this conversation). Ask in chat; do not guess a
name, path, or research direction.

| Ask? | Item | Default if they defer |
|------|------|------------------------|
| **Required** | **Project name** — display title; also becomes `config.yml` `name` (slugified) | none — ask the researcher |
| **Required** | **Destination path** — where the new lab directory should live | `../<slug>` next to this AutoLab checkout (confirm before using) |
| **Required** | **One-line direction** — what this lab is for (not a full thesis) | none — ask the researcher |
| Optional | `git init` + initial commit | **yes** (`--git-init`) |
| Skip for now | `lib` / `--package` | **omit** — do not ask; most labs never need a package. Add `lib/src/<name>/` later via promote-lib |

Hard rules:

- Never invent `--name` or `--dest`.
- Never scaffold from a vague prompt like “make me a lab” without the three required answers.
- Do not open an `lib` / package interview unless the researcher brings it up.
- A full scientific `wiki/thesis.md` is **not** required at create time; the one-liner is enough
  to orient the new README. Leave thesis provisional unless they volunteer more.

### Scaffold

From the AutoLab repo root, only after the interview:

```bash
python skills/autolab/scripts/create_project.py \
  --name my-lab \
  --dest ../mylab \
  --git-init
```

Add `--package mypkg` only when the researcher explicitly wants a shared package seeded now.

What it does:

- Full-copies this template (minus template-only paths)
- Clears project-zone payloads (empty `references` / `labs` / `wiki` scaffolds)
- Writes `config.yml` and a human root `README.md` (project identity). Keeps template `AGENTS.md` /
  `CLAUDE.md` from the copy — those stay OS-synced thereafter  <!-- rules-lint: allow -->
- **Removes `skills/autolab/`** from the new lab
- Localizes `.auto-research/` (minimum scaffold on disk; consumer `.gitignore` ignores the whole folder)
- Installs the **consumer** sync workflow from
  `skills/autolab/workflows/lab-os-sync.example.yml` →
  `.github/workflows/lab-os-sync.yml` (`repository: EverettYou/autolab`).
  AutoLab’s own CI stays under `.github/workflows/` (e.g. `release-tag.yml`) and must
  **not** carry this consumer workflow — running `sync_apply` into AutoLab would delete
  `skills/autolab`.

### After create

1. Fold the **one-line direction** into the new lab’s `README.md` opening (keep the AutoLab layout
   help; do not replace the whole file with marketing copy).
2. If they gave only the one-liner, leave `wiki/thesis.md` as the provisional placeholder (or put
   that sentence under **Summary** and keep `status: provisional`).
3. Tell them the created path and how to `cd` + `./run.sh`.

## Sync into a consumer

```bash
python skills/autolab/scripts/sync_apply.py \
  --from . \
  --to ../my-lab \
  --bump-pin
```

Use `--dry-run` first. Opens no PR by itself; consumer CI workflows call the same script and
open a PR. **Never** `--to` this AutoLab checkout (`sync_apply` refuses if `skills/autolab`
is present).
Consumer workflow lives only in this skill: `workflows/lab-os-sync.example.yml`
(`repository: EverettYou/autolab`). `create_project` and every `sync_apply` upsert it to the
lab’s `.github/workflows/lab-os-sync.yml` (template `.github/workflows/` stays template-only;
consumers never keep `skills/autolab/`).

Sync registry is `scripts/sync_apply.py` (`SYNC_TREES` / `SYNC_FILES` + workflow helper):

- **Every sync:** `skills/` (except this skill), `dashboard/`, `run.sh`, `AGENTS.md`, `CLAUDE.md`, `labs/_tools/`, floor READMEs (`labs/`, `references/`, `notes/`, `lib/`, `wiki/`), `wiki/system/`, consumer `.github/workflows/lab-os-sync.yml` (from this skill’s example)  <!-- rules-lint: allow -->
- **Bootstrap-once:** `.auto-research/` if missing (READMEs from the template; `state.json` is
  always the empty seed — never the template’s live loop); `wiki/taxonomy.yml` if missing
  (consumer owns the living `topics` list thereafter — never overwrite on sync)
- **Never sync:** project payloads (dated labs, reference bodies, domain wiki ledgers, `wiki/taxonomy.yml` after first copy, notes manuscripts, lib code, live catalogs, consumer root README/`config.yml`); template-only this skill. `create_project` starts consumers with empty science floors.

`--bump-pin` updates the consumer `config.yml` `os_version` from this template's `config.yml` `os_version`.

## Identity

| Repo | Has `skills/autolab/`? |
|------|-------------------------|
| AutoLab (template) | yes |
| Any scaffolded / synced consumer | no |
