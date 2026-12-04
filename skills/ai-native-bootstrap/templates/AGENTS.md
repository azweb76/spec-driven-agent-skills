# Agent instructions

Read `CONSTITUTION.md` before touching this repository.

## Skill chain

1. `intent-capture` — human writes `intents/` (models do not edit).
2. `spec-authoring` — frozen acceptance criteria in `specs/`.
3. `planning` — 2–5 minute tasks in `plans/`.
4. `implementation` — TDD in a fresh worktree per task.
5. `audit` — spec + diff only; reports in `audits/`.

If the repo has a `skills/` pack, follow `skills/<name>/SKILL.md`.

## Do not

- Edit committed files under `intents/`, `specs/`, `plans/`, `audits/`.
- Implement without a covering frozen spec.
- Write production code before a failing test.
- Patch behavior from an audit without a new spec version when the spec is
  the thing that must change.

```bash
python -m pytest
python scripts/check_gates.py
```
