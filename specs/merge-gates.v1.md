---
id: merge-gates
version: 1
status: frozen
intent: intents/2026-12-04-merge-gates.md
supersedes: null
frozen_at: 2026-12-04
content_hash: 6690e4810de5433fc3be20e2403cc7f9114e84ea3302beea8edf17e9c0f7ecf8
covers:
  - scripts/**
  - scripts/check_gates.py
---

# Merge gates for spec-driven work

## In scope

- Deciding whether a candidate change may merge under the constitution.
- Validating skill documents that teach agents the workflow.
- Validating frozen acceptance documents.
- Detecting rewrites of committed workflow artifacts.
- Binding implementation paths to frozen acceptance documents.

## Out of scope

- Running the project's full test suite (a separate required gate).
- Judging whether a spec's scenarios are product-correct.
- Network hosting or forge permissions.

## Inputs

| Name | Constraints |
|------|-------------|
| Repository tree | UTF-8 files; skills live under a skills directory; specs under a specs directory |
| Changed paths | Paths relative to the repository root, with add/modify/delete/rename status versus a base revision |
| Skill document | Markdown with YAML frontmatter |
| Spec document | Markdown with YAML frontmatter including status |

## Outputs

| Name | Constraints |
|------|-------------|
| Verdict | Pass only when every check below passes; otherwise fail with one message per violation |
| Spec digest | SHA-256 hex of canonical spec bytes |

## Invariants

- Property: for every skill document, frontmatter contains `name` equal to
  its parent directory name and a `description` long enough to state when
  to use the skill (at least 40 characters).
- Property: for every spec with `status: frozen`, `content_hash` equals the
  SHA-256 hex of canonical bytes: frontmatter without the `content_hash`
  line, then `---`, then the body, UTF-8, LF, trailing newline.
- Property: mutating the `content_hash` field alone does not change the
  digest; mutating any other field or the body does.
- Property: committed files under `intents/`, `specs/`, `plans/`, and
  `audits/` may appear as adds versus the base revision; modify, delete, and
  rename of those paths are violations.
- Property: if any changed path is an implementation path (`scripts/` or
  `src/` prefix), at least one frozen spec exists and at least one frozen
  spec `covers` glob matches that path; otherwise the change is a violation.
- Property: changes that are not implementation paths do not require a
  covering spec.

## Scenarios

```gherkin
Feature: Skill document shape

  Scenario: Well-formed skill
    Given a skill document whose name matches its directory
    And a description of at least 40 characters stating when to use it
    When the skill check runs
    Then the verdict includes no skill violations

  Scenario: Name mismatch
    Given a skill document whose name does not match its directory
    When the skill check runs
    Then the verdict fails

Feature: Frozen spec hash

  Scenario: Hash matches
    Given a frozen spec whose content_hash matches canonical bytes
    And the spec lists at least one covers glob
    When the frozen-hash check runs
    Then the verdict includes no hash violations

  Scenario: Body edited after freeze without new version
    Given a frozen spec whose body no longer matches content_hash
    When the frozen-hash check runs
    Then the verdict fails

Feature: Append-only artifacts

  Scenario: New intent file
    Given a changed path intents/new.md with status added
    When the append-only check runs
    Then the verdict includes no append-only violations

  Scenario: Edited spec file
    Given a changed path specs/merge-gates.v1.md with status modified
    When the append-only check runs
    Then the verdict fails

Feature: Implementation requires coverage

  Scenario: Covered script change
    Given a frozen spec that covers scripts/**
    And a changed path scripts/check_gates.py
    When the coverage check runs
    Then the verdict includes no coverage violations

  Scenario: Uncovered implementation change
    Given no frozen spec covers src/app.py
    And a changed path src/app.py
    When the coverage check runs
    Then the verdict fails
```

## Open questions
