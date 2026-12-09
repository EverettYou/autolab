# Idle (backstop, not a parking lot)

Detail for idle probes in `skills/auto-research/SKILL.md`.
`$L` is `.venv/bin/python skills/auto-research/scripts/loop_state.py`.

## Prefer seeking work

Prefer staying `running` and **finding work**: unblocked tasks, maintain / side tracks, supervisor
refill. Work without a GPU and without a researcher answer almost always exists — do not enter idle
lightly.

## Soft-idle is forbidden

**Soft-idle** means `status` stays `running` (or `idle` is null) while `next_action` parks the loop
with waiting language (`Idle: …`, `Waiting for …`, `wait for <other session|platform|researcher>`).
That is a skill miss: it bypasses this page’s entry rules and turns every research tick into a no-op.

While `status` is `running`:

- `next_action` must be a **concrete research or supervisor step** the next tick can execute.
- To wait on an external condition, enter formal idle: `$L idle --reason … --lift-when … --detail …`.
- `$L set-next` / `log-action --next` **reject** soft-idle wording when status is `running`
  (`loop_state.py`); `validate` / lint fail the same shape if it appears by hand-edit.

## Not a stop and not light idle

None of these alone is a stop or an idle entry: an empty or blocked task list, a pending question,
no GPU, an unknown runtime, a failed push, an unmerged pull request, another writer's files, the
researcher being away, “work owned by another session,” or “platform still in build.” First seek
side work and have the supervisor refill. CONCLUDE closes one thread of work, never the loop. Idle
is allowed only as this backstop after those paths fail, with `reason` + `lift_when`.

## When to enter

Enter idle only after seeking work has also failed, with an explicit record the **next** tick can
probe without reloading the full research context:

| `reason` | When |
| --- | --- |
| `router-empty` | Router cannot pick any next step after side work + supervisor refill failed |
| `repeated-tick` | About **5** consecutive ticks returned the same substance (same fingerprint / no new artifact) |
| `supervisor-refill-failed` | Supervisor tried to refill (including a **project-plan gap check**) and still produced nothing runnable |
| `other` | Rare; `detail` must still justify why seeking work failed |

Required on entry (`$L idle --reason … --lift-when … --detail …`):

- **why** (`reason` + `detail`) — not a dump-and-ignore;
- **`lift_when`** — concrete exit condition (e.g. “thread-042 gets a researcher reply”, “an
  unblocked task appears”, “deliverable is set”);
- **fingerprint** — auto-captured (tasks / threads / `next_action`); optional
  `--same-tick-streak N` for `repeated-tick`.

`$L start` clears `idle`. `$L pause` clears `idle` and deregisters the scheduler. Idle **keeps** the
scheduler so cheap probes still fire.

## “Other session” / external owner

If the only candidate work is marked owned by another agent or session:

1. Check whether that owner has landed progress against the named blocker (commits, lab stage, gate
   phase) within a few hours / since the last supervisor tick.
2. If an **incomplete active lab** or open integration gate **matches** the blocker, that work is
   **runnable for this loop** unless a Thread explicitly assigns it elsewhere — queue or advance it.
3. If the owner is silent and reclaiming is irreversible or ownership is disputed, open a Thread;
   do **not** soft-idle. Continue with other refill work meanwhile.
4. Only after supervisor refill against the standing project plan / research-scope still yields
   nothing runnable may you enter formal idle with `lift_when` naming the owner’s artifact.

## Idle probe

While `status` is `idle`, a tick is an **idle probe**, not a research tick: run `$L idle-check`
first. If the fingerprint is unchanged and `lift_when` is unmet, end the tick without loading the
full wiki / lab / task context. If something changed or `lift_when` looks met, `$L start` and resume
the main loop.
