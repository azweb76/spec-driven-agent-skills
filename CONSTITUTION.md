# Constitution

Non-negotiable rules for this repository and for any repository bootstrapped
with the `ai-native-bootstrap` skill. Agents do not vote on these. Humans may
amend them only by adding a new dated amendment file under `audits/` or a new
versioned constitution note — never by silently editing history of frozen
artifacts.

## 1. Spec-first

No production code, no implementation pull request, and no merge of
implementation changes without a **frozen** spec in `specs/` that covers the
behavior being changed. Intent is not a spec. A plan is not a spec. Tests are
not a spec.

## 2. Tests are necessary and insufficient

Every implementation follows TDD: a failing test first, then the minimum
production code to pass. Passing tests are a merge **input**, not the sole
merge **gate**. Self-authored tests cannot be the only evidence that the
change is correct. Frozen acceptance criteria plus an isolated audit (and
human sampling of judgment calls) are required.

## 3. Append-only artifact chain

`intents/`, `specs/`, `plans/`, and `audits/` are **append-only** once
committed.

- Do not edit or delete a committed file in those directories.
- A change in meaning is a **new versioned file**.
- Earlier skills' artifacts are read-only to later skills.
- A frozen spec is never rewritten. A successor spec **supersedes** it by
  declaring `supersedes:` on the new file. The old file stays frozen.

## 4. Skill order is strict

The only legal sequence:

1. `ai-native-bootstrap` (once per repository)
2. `intent-capture`
3. `spec-authoring`
4. `planning`
5. `implementation`
6. `audit`

Audit findings that change required behavior return to **spec-authoring**
(new spec version), not to a silent code patch. Implementation may retry
against the **same** spec only when the code fails to meet already-frozen
criteria.

## 5. Isolation of authoring roles

- The **intent** is written by a human. Implementing models may read it and
  must never edit it.
- The **spec** is written by a human or a separate frozen model that does not
  see the builder's session, tools, or scratchpads.
- The **auditor** receives only the frozen spec and the diff. It does not
  receive the builder's conversation history.

## 6. Problem-space specs

Specs describe inputs, outputs, invariants, and edge cases. They do not
contain repository file paths, line numbers, function names, or framework
choices. Those belong in plans.

## 7. Small plans, fresh builders

Plan tasks are 2–5 minutes of focused work, each with an interface, a failing
test, and a verifiable step. Each task is executed by a **fresh** subagent in
an isolated git worktree branched from a green test baseline.

## 8. Production-before-test is a restart

If production code is written before a failing test exists for that behavior,
delete the production change and start the task over. No exceptions.
