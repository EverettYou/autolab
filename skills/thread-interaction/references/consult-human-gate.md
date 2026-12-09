# Consult-human gate (rationale)

Procedure: parent [`SKILL.md`](../SKILL.md) § Consult-human gate. This note is the why; keep
AGENTS.md / consumer READMEs to a one-line principle that links the skill.

## Purpose

Auto-research exists to **advance the research plan**: decidable evidence on questions that matter.
Side work (verification, benchmarks, packaging) supports that; it is not a license to chase
self-imposed exactness until a human must pick among near-identical options.

Tolerance is part of research competence. If ordinary resampling or equivalent operational choices
would not change the claim, decide — do not escalate housekeeping to a Thread.

## Pursue when the signal is promising (default posture)

A competent researcher who sees a **promising positive result** does **not** pause for permission to
take the obvious next steps. They pursue: the next regime, the natural baselines, the known gap from
prior work. **Having a clear next direction is the opposite of being lost** — do not open a Thread
whose only job is to authorize that pursuit.

Examples of “obvious next,” not human gates: open the next noise regime after a code-capacity win;
compare against the baselines that already defined the gap; run the next cell the PLAN already ranked.

Ask a human only when you are genuinely **lost**: spinning in place, no progress, no credible next
experiment. **Before any such ask, realign first:**

1. Restate the program’s **original / macroscopic goal**.
2. Check whether you **diffused** or did a **random walk** away from it.
3. **Pull back** toward the goal; try the ranked obvious forks yourself.
4. Only if that still fails — avenues tried, no new direction — is a Thread `question` warranted.

Waiting for “approval to open the next line” after a positive signal is over-conservative and fails
this gate.

## What is worth stopping for

Ask only when **at least one** holds:

1. **Program fork** — options send the lab down meaningfully different programs (different claim,
   different main-line experiment, drop/replace a line the researcher ordered).
2. **Irreversible or expensive loss** — hard-to-regenerate artifacts; external systems; credentials;
   commitments beyond the task’s compute tier.
3. **Only a human can act** — host relaunch, secrets, tool-permission allows (state exactly what to run).
4. **True underdetermination on a main-line claim** — evidence does not decide, **and** the branches
   change what “done” means for the active deliverable.

Do **not** stop for near-tied operational choices, self-set exact bars that do not change the
conclusion within ordinary tolerance, missing convenience artifacts when a regeneration /
fresh-sample / already-scored path exists, or “confirm my default” when the default is already
research-competent.

## The five checks

| # | Check | Fail ⇒ |
|---|---|---|
| 1 | **Stakes** — A vs B: concrete change to the research plan / active deliverable? | No → decide yourself |
| 2 | **Main line vs side** — main question, or verification / benchmark / packaging? | Side + small stakes → decide yourself |
| 3 | **Distinguishability** — outcomes scientifically distinguishable for the claim? | Nearly equivalent → decide yourself |
| 4 | **Self-solvability** — standing procedure / PLAN / ordinary tolerance already decides? | Yes → decide yourself |
| 5 | **Default** — obvious research-competent default if silent? | Take it unless (1)–(3) fork the program |

Gate fails → do not open a `question`. Gate passes → full Options + Suggested + Default if silent;
block only tasks that truly cannot proceed.

## Worked anti-pattern

Scientific verdict already in on the main paired suite; loop opens a no-default Thread whose options
are near-equivalent housekeeping (exact artifact vs statistically equivalent fresh samples vs stop)
on **side** polish work. That fails the gate: auto-answer and keep moving.
