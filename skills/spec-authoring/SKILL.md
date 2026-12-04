---
name: spec-authoring
description: Use when turning a committed intent into frozen acceptance criteria with pass/fail scenarios, or when writing a new spec version that supersedes an older one. Do not use to plan tasks, write production code, or edit a frozen spec in place.
---

# Spec authoring

## Purpose

Translate one intent into testable acceptance criteria in the **problem
space**: inputs, outputs, invariants, and edge cases. The spec is the source
of truth for planning, implementation, and audit.

Author is a **human** or a **separate frozen model** that never sees the
builder's conversation, tools, or hidden scratchpads. Builders do not write
specs.

## Inputs

- Exactly one committed intent file under `intents/`.
- Optional: a prior frozen spec this version supersedes (read-only).
- Optional: an audit report that requested a spec change (read-only).

Do not take the builder's session history as input.

## Outputs

- A new file `specs/<id>.v<N>.md` with YAML frontmatter.
- Drafts may exist uncommitted. Once committed, the file is never edited.
- When freezing: `status: frozen` and a `content_hash` of canonical bytes.

## Owned artifact

`specs/*.md` — append-only after commit. Read-only to planning,
implementation, and audit. Never rewritten by those skills.

## Hard rules

1. Stay in the problem space. **Forbidden in the spec body and examples:**
   repository file paths, line numbers, function or class names, framework
   names, language names used as design choices, commit SHAs, PR numbers.
2. Every acceptance criterion is pass/fail. Prefer Gherkin scenarios and/or
   property-based assertions.
3. Do not invent outcomes absent from the intent. If the intent is ambiguous,
   list `Open questions` and keep `status: draft` (uncommitted or a new draft
   version). Do not freeze.
4. Do not modify a committed spec. To change behavior, add `vN+1` with
   `supersedes: specs/<id>.vN.md`. Leave `vN` untouched (still frozen).
5. The current spec for an `id` is the frozen file with the highest `version`
   that no later frozen spec lists in `supersedes`.
6. `content_hash` is SHA-256 hex of canonical content: UTF-8, LF newlines, YAML
   frontmatter **without** the `content_hash` line, then `---`, then the body.
   Changing any other field or the body invalidates the hash.
7. Frozen specs should include `covers:` glob patterns naming implementation
   paths this spec authorizes. Merge gates use this list. Globs are a
   **gate binding**, not a design. Keep them in frontmatter only.

## Freezing and superseding

### Freeze checklist

1. Open questions is empty or explicitly deferred in `Out of scope`.
2. Scenarios cover happy path, at least two edges, and one failure/reject path.
3. Invariants are written as properties that must hold for all inputs in scope.
4. Set `status: frozen`, `frozen_at` (UTC date), and compute `content_hash`
   with `python scripts/check_gates.py hash path/to/spec.md` (or the equivalent
   in a bootstrapped repo).
5. Commit the new file only.

### Supersede procedure

1. Read the intent (and the audit, if any) plus the old frozen spec.
2. Write `specs/<id>.v<N+1>.md` with `version: N+1` and
   `supersedes: specs/<id>.vN.md`.
3. Repeat freeze checklist. Do not edit `vN`.

## Procedure

1. Confirm isolation: you are not the implementing subagent.
2. Read only the intent (plus prior spec/audit if superseding).
3. Copy `templates/spec.md`.
4. Restate the outcome as inputs, outputs, and invariants — no how.
5. Write Gherkin `Feature` / `Scenario` blocks and/or `Property` assertions.
6. If blocking questions remain, stop at draft; do not freeze.
7. Freeze, hash, commit.

## Templates

Use [templates/spec.md](templates/spec.md).

## Exit / handoff

Ready for `planning` when:

- `status: frozen`
- `content_hash` verifies
- A builder can write tests from the scenarios without asking how to structure
  the code

Handoff payload: the frozen spec path only.
