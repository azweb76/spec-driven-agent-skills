# Constitution

Non-negotiable rules for this repository. Agents do not vote on these.

## 1. Spec-first

No production code merge without a frozen spec in `specs/` that covers the
behavior being changed. Intent is not a spec. A plan is not a spec. Tests are
not a spec.

## 2. Tests are necessary and insufficient

TDD is mandatory: failing test first. Passing tests are not the sole merge
gate. Frozen acceptance criteria plus an isolated audit (and human sampling
of judgment calls) are required. Self-authored tests cannot be the only
evidence of correctness.

## 3. Append-only artifact chain

Committed files under `intents/`, `specs/`, `plans/`, and `audits/` are never
edited or deleted. Changes in meaning are new versioned files. A successor
spec supersedes a frozen spec by declaring `supersedes:` on the new file.

## 4. Skill order is strict

bootstrap (once) → intent-capture → spec-authoring → planning →
implementation → audit. Behavior gaps found in audit return to spec-authoring.

## 5. Isolation of authoring roles

Humans own intents. Specs are written without the builder's session.
Auditors receive only the frozen spec and the diff.

## 6. Problem-space specs

No file paths, line numbers, or function names in spec bodies. Gate
`covers:` globs live in spec frontmatter only.
