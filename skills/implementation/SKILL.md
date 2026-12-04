---
name: implementation
description: Use when a committed plan exists and the next 2-5 minute task must be built with strict TDD in an isolated git worktree by a fresh subagent. Do not use to author specs, edit plans, skip tests, or continue a previous builder's session into the next task.
---

# Implementation

## Purpose

Execute **one plan task** with test-driven development and no exceptions.
Production code is the last thing you write, never the first.

Work happens in an isolated git worktree branched from the plan's green
baseline. Each task is a **fresh subagent** that receives the frozen spec
(read-only), the plan (read-only), and the task id — not prior builder chat.

## Inputs

- Frozen spec path (read-only).
- Plan path (read-only) and the single task id (`T01`, `T02`, …).
- Git ref `baseline_ref` from the plan, already green.

## Outputs

- Commits on a task branch in a worktree.
- Tests that encode the task's assertions.
- Production code that exists only because those tests failed first.

This skill does **not** own files under `intents/`, `specs/`, `plans/`, or
`audits/`.

## Owned artifact

The task branch / worktree (code and tests). Not the spec, not the plan.

## Hard rules

1. **TDD, zero exceptions.** For the behavior in this task: write a failing
   test, watch it fail, write production code, watch it pass.
2. If production code for that behavior already exists **before** the failing
   test was added and observed, **delete the production change and restart**
   the task. Do not "add the test after."
3. One fresh subagent per task. Do not keep context to "save time" on T02.
4. Isolated worktree: `git worktree add` from `baseline_ref` (or from the
   previous task branch after it is green). Do not hack on a dirty main tree.
5. Do not edit the spec or plan. If they are wrong, stop and hand back.
6. Do not implement untraced behavior "while you are here."
7. Do not weaken a test to make it pass.
8. Stop at the task's done-check. Do not start the next task.

## Procedure

1. Spawn a fresh subagent with only: spec path, plan path, task id, baseline.
2. `git fetch` as needed. Confirm `baseline_ref` tests are green.
3. Create a worktree and branch:

   ```bash
   git worktree add -b impl/<plan-id>/<task-id> /tmp/wt-<task-id> <baseline_ref>
   cd /tmp/wt-<task-id>
   ```

4. Write the failing test exactly as the plan sketches (paths may be filled
   in; assertions must match the spec trace).
5. Run it. Save the failure output. If it passes, the test is wrong or the
   work is already done — stop and report; do not add production code.
6. Write the minimum production code.
7. Run the task tests and the full suite required by the repo.
8. If red, fix production code only (not tests) unless the test disagrees with
   the spec — then stop for spec-authoring.
9. Commit on the task branch. Do not merge. Handoff the branch name.

Use [templates/tdd-log.md](templates/tdd-log.md) in the subagent notes if the
team wants a record; do not commit it under `specs/` or `intents/`.

## Templates

- [templates/tdd-log.md](templates/tdd-log.md)
- [templates/worktree.md](templates/worktree.md)

## Exit / handoff

The task is done when:

- The failing test was observed red, then green.
- The suite on the worktree is green.
- No spec/plan files changed.

Handoff: task id, branch name, worktree path, test command + result.
Next task: new subagent, new worktree (or the same branch only after green).
After the last task: `audit`.
