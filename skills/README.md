# Skills

Tool-agnostic lab procedures. Any agent opens `skills/<name>/SKILL.md` from a
clone and follows it. Pair with [`dashboard/`](../dashboard/README.md) as the
other system surface.

This tree is **sync zone**: Lab OS sync upserts shared procedures into consumer
labs. Consumers may also add their own skills here. Do **not** treat the set of
folders under `skills/` as fixed, and do **not** maintain a skill index in this
file — the filesystem is the index.

## Discover and use

1. **List** `skills/*/SKILL.md` (or the directories under `skills/`) to see what
   exists in this checkout.
2. Read a skill’s **frontmatter** (`name`, `description`, `usage`) to decide
   whether it matches the intent.
3. Open that skill’s `SKILL.md` and follow it. Prefer its scripts under
   `skills/<name>/scripts/` over inventing parallel steps.
4. Route from intent in [`AGENTS.md`](../AGENTS.md); when unsure, list again
   rather than assuming a remembered roster.

A skill that is absent from this tree is not available here (template-only or
project-private skills come and go with the checkout).

## Layout of each skill

Every skill is one directory:

```text
skills/<name>/
  SKILL.md           # required — procedure + YAML frontmatter
  scripts/           # optional — bash/python entrypoints the skill names
  references/        # optional — contracts, schemas, longer protocol notes
  templates/         # optional — files the skill copies into the project
  tests/             # optional — tests for this skill’s scripts
```

Rules that stay true as the roster changes:

- **Directory name = skill name.** Frontmatter `name` must match the folder.
- **`SKILL.md` is the contract.** Frontmatter needs `name`, `description`, and
  `usage`. Body is the procedure the agent follows.
- **One concern per skill.** Do not invent side checklists outside `skills/`.
- **Scripts live with the skill.** Cite them as `skills/<name>/scripts/…` from
  the repo root.
- **Stay tool-agnostic.** Procedures must work for any coding agent; no
  vendor-only config paths or assistant-specific tooling in skill prose.
- **Project identity stays out.** Domain science and lab identity live in
  `references/`, `labs/`, `wiki/`, `notes/`, `lib/`, and root `README.md` /
  `config.yml` — not as a hard-coded skill list here.

## Adding a skill

Create `skills/<name>/` with a valid `SKILL.md`. List the tree to confirm it
shows up; no catalog edit is required. If the skill is Lab OS (shared across
labs), land it in the AutoLab template so sync carries it. If it is
project-private, keep it only in that consumer — sync must not delete unknown
skill folders, and this README must not pretend to enumerate them.
