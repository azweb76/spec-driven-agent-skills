---
name: audit
description: Use when implementation work claims to be complete and a reviewer subagent must check the frozen spec plus the diff only — never the builder's session — for acceptance compliance and code quality. Do not use to write features, edit specs in place, or judge work from chat history.
---

# Audit

## Purpose

Review a change as an isolated second model (or a human). Prove that the diff
satisfies the frozen spec and that the code is maintainable and safe enough
to merge. Capture judgment calls that tests cannot express for a **human
sample**.

The auditor receives **only**:

- The frozen spec file(s) in force for this change.
- The git diff (and the test output if provided as a command result, not as
  the builder's narrative).

The auditor must not read the builder's session history, scratchpads, or
"what I meant to do" comments outside the diff.

## Inputs

- Frozen spec path(s) with verified `content_hash`.
- Diff: `git diff <baseline_ref>...<head>` (implementation + tests only).
- Optional: CI log.

Forbidden inputs: builder chat, plan annotations that add requirements, extra
specs that are still drafts unless the claim is that they are frozen.

## Outputs

- `audits/<spec-id>.v<spec-version>.<utc-stamp>.md`
- Verdict: `pass`, `reject-implementation`, or `return-to-spec`.

## Owned artifact

`audits/*.md` — append-only. Audits never patch specs, plans, or intents.

## Hard rules

1. Do not read builder history. If you already have it, discard it and start
   a new subagent.
2. Spec compliance is pass/fail against named scenarios and invariants.
3. **Behavior fixes go to the spec first** when the required behavior is
   missing, wrong, or newly discovered. Write `return-to-spec` and list the
   gaps. Spec-authoring produces `vN+1`. Do not instruct the builder to
   "just patch it."
4. If the spec already requires the behavior and the diff simply fails it,
   verdict is `reject-implementation`. Retry implementation on the **same**
   spec. Still do not edit the spec.
5. Code quality: structure, naming, duplication, error handling, injection,
   secrets, unsafe defaults. Quality-only issues that do not change
   acceptance criteria may be `reject-implementation` with a new plan on the
   same spec — not a silent rewrite of the spec.
6. Humans sample at least the `judgment_calls` section. Agents do not auto-merge
   when that section is non-empty.
7. Never modify `intents/`, `specs/`, or `plans/`.

## Procedure

1. Spawn a reviewer subagent with spec paths + diff only.
2. Verify spec hashes.
3. For each scenario and invariant, mark `pass`, `fail`, or `untested`.
4. Review the diff for quality and security (checklist in the template).
5. Fill `judgment_calls` for anything no test can express (tone, ethics,
   product taste, accessibility nuance, operational risk).
6. Choose a verdict. If `return-to-spec`, the next skill is spec-authoring
   with this audit as extra read-only input.
7. Commit only the new audit file.

## Templates

Use [templates/audit.md](templates/audit.md).

## Exit / handoff

| Verdict | Next |
|---------|------|
| `pass` and empty `judgment_calls` | merge gates / human merge |
| `pass` with `judgment_calls` | human sample, then merge or return-to-spec |
| `reject-implementation` | implementation (same spec, new plan file if the plan was wrong) |
| `return-to-spec` | spec-authoring → new frozen spec → new plan → implementation → audit |

Handoff payload: audit path and verdict only.
