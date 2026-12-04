# Agent instructions

Read this file before creating, editing, or committing anything in this
repository. This repo is a **spec-driven skill pack** that dogfoods its own
workflow.

## Before you touch anything

1. Read `CONSTITUTION.md`. Those rules are not optional.
2. Identify which skill you are executing. If you are unsure, stop.
3. Take as input **only** the artifact the current skill is allowed to read.
4. Write **only** the artifact the current skill owns.
5. Do not modify committed files under `intents/`, `specs/`, `plans/`, or
   `audits/`. Add a new versioned file instead.

## Skill chain

| Order | Skill | Reads | Writes |
|------:|-------|-------|--------|
| 0 | `ai-native-bootstrap` | existing repo (once) | dirs, CI, `AGENTS.md`, `CONSTITUTION.md`, draft specs |
| 1 | `intent-capture` | human | `intents/*.md` (human-owned; models do not edit) |
| 2 | `spec-authoring` | one intent | `specs/*.md` |
| 3 | `planning` | one frozen spec | `plans/*.md` |
| 4 | `implementation` | one plan | code + tests in a worktree |
| 5 | `audit` | frozen spec + diff | `audits/*.md` |

Skills live in `skills/<name>/SKILL.md`. Follow the active skill's hard rules
and exit criteria. Templates live in `skills/<name>/templates/`.

## Merge gates

CI (`scripts/check_gates.py` and `.github/workflows/ci.yml`) enforces:

- Every `skills/*/SKILL.md` has valid YAML frontmatter (`name`, `description`).
- `name` matches the skill directory.
- Frozen specs have a `content_hash` that matches canonical content.
- Gated paths (`scripts/`, `src/`, `skills/`, `.github/workflows/`,
  `pyproject.toml`) cannot change unless a frozen spec **covers** those
  paths **and** that spec was already frozen on the git base.
- Committed files under `intents/`, `specs/`, `plans/`, `audits/` are never
  modified or deleted in a commit; only added.
- The CI workflow still runs pytest and `scripts/check_gates.py` with
  `fetch-depth: 0`.

CI does not enforce TDD-first or author/auditor isolation; those stay in
this file and `CONSTITUTION.md`.

## Implementation constraints

- TDD with zero exceptions. Failing test first.
- Do not use the builder's tests as the only proof of correctness.
- Do not put file paths or line numbers in specs.
- Do not "fix" audit behavior gaps in code until a new spec version exists,
  unless the frozen spec already requires the behavior and the code is simply
  wrong — then retry implementation against the same spec.

## Commands

```bash
python -m pytest
python scripts/check_gates.py
```
