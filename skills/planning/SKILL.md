---
name: planning
description: Use when a frozen spec exists and must be sliced into 2-5 minute tasks with interfaces, failing tests, and verifiable steps before any implementation. Do not use to write production code, freeze specs, or rewrite a spec.
---

# Planning

## Purpose

Turn **one frozen spec** into a sequence of tiny, independently verifiable
tasks. Each task names the interface it will introduce, the failing test that
proves the gap, and the step that makes that test pass.

The plan may **quote** the spec (scenario titles, invariant text). It must
**never rewrite** the spec or "clarify" acceptance criteria in place.

## Inputs

- Exactly one frozen spec (`status: frozen`, hash verified).
- The intent is optional background; if it conflicts with the spec, the spec
  wins and you stop — that conflict is a spec-authoring job.

## Outputs

- `plans/<spec-id>.v<spec-version>.md` (or `.v<spec-version>.p<plan-revision>.md`
  if a new plan is needed for the same spec).
- Committed plans are append-only. A bad plan becomes a new file.

## Owned artifact

`plans/*.md` — read-only to implementation and audit.

## Hard rules

1. Do not edit `specs/` or `intents/`.
2. Tasks are sized for **2–5 minutes** of implementation work, not 2–5 minutes
   of reading. Split anything larger.
3. Every task includes: interface (names + signatures in the solution space),
   failing test sketch, verifiable done-check, and the spec scenario(s) it
   traces to.
4. Order tasks so each leaves tests green before the next starts.
5. Do not pre-write production code in the plan. Interfaces and test sketches
   only.
6. If the spec is missing an edge the plan needs, **stop** and hand back to
   spec-authoring. Do not smuggle new acceptance criteria into the plan.

## Procedure

1. Verify the spec: `python scripts/check_gates.py hash <spec>` matches
   `content_hash`, and `status` is `frozen`.
2. Copy `templates/plan.md`.
3. List scenarios and invariants. Each must appear in at least one task.
4. Slice: types/interfaces first, then one behavior per task, then glue.
5. For each task, write a test that would fail on the green baseline.
6. Record worktree baseline: the ref tests are green on.
7. Commit only the new plan file.

## Templates

Use [templates/plan.md](templates/plan.md).

## Exit / handoff

Ready for `implementation` when:

- Every spec scenario and invariant is traced to a task.
- Task 1 can run in a fresh worktree off a green baseline.
- No task requires reading the builder's future session.

Handoff payload: the plan path, plus the frozen spec path (read-only).
