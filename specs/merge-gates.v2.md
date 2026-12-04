---
id: merge-gates
version: 2
status: frozen
intent: intents/2026-12-04-merge-gate-hardening.md
supersedes: specs/merge-gates.v1.md
frozen_at: 2026-12-04
content_hash: 6f7a329f41b21a50c3ca16feb874bc764e88af4c0e2b0e3f63cd16356f0bc78f
covers:
  - scripts/**
  - scripts/check_gates.py
  - src/**
  - .github/workflows/**
  - skills/**
  - pyproject.toml
---

# Merge gates for spec-driven work (v2)

## In scope

- Deciding whether a candidate change may merge under the constitution.
- Validating skill documents that teach agents the workflow.
- Validating frozen acceptance documents.
- Detecting rewrites of committed workflow artifacts.
- Binding gated paths to frozen acceptance documents.
- Choosing the git revision a change is compared against.
- Detecting a missing or unresolvable comparison revision.
- Requiring that a covering frozen spec already exist at that revision.
- Detecting a CI definition that no longer invokes the merge-gate checker
  with full history.

## Out of scope

- Running the project's full test suite (a separate required gate).
- Judging whether a spec's scenarios are product-correct.
- Network hosting or forge permissions.
- Proving that tests were written before production code.
- Proving that spec authors and auditors were isolated from the builder.

## Inputs

| Name | Constraints |
|------|-------------|
| Repository tree | UTF-8 files; skills live under a skills directory; specs under a specs directory |
| Changed paths | Paths relative to the repository root, with add/modify/delete/rename status versus a base revision |
| Skill document | Markdown with YAML frontmatter |
| Spec document | Markdown with YAML frontmatter including status |
| Event context | Pull-request base ref, or push before-revision, or an explicit base override |
| CI workflow document | Text of the continuous-integration definition that is supposed to run tests and merge gates |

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
- Property: a `content_hash` value is parsed as a string even when it
  contains only decimal digits.
- Property: committed files under `intents/`, `specs/`, `plans/`, and
  `audits/` may appear as adds versus the base revision; modify, delete, and
  rename of those paths are violations.
- Property: the base revision for a pull request is the pull request's
  target branch; the base revision for a push is the revision the branch
  pointed at before the push (or the first-parent of HEAD when that
  before-revision is absent but history exists). The current branch name
  is not a valid base when it resolves to the same commit as HEAD.
- Property: if no base revision can be resolved, the verdict fails, except
  when an explicit local opt-out is set. The opt-out is not used in CI.
- Property: if any changed path is a gated path, at least one frozen spec
  exists and at least one frozen spec `covers` glob matches that path;
  otherwise the change is a violation.
- Property: gated paths are implementation trees (`scripts/`, `src/`),
  skill documents (`skills/`), continuous-integration workflow documents
  (`.github/workflows/`), project packaging metadata (`pyproject.toml`),
  and the merge-gate checker itself.
- Property: documentation-only paths (including README, DESIGN, license,
  constitution, agent instructions, examples, and tests) are not gated
  paths and do not require a covering spec.
- Property: for every gated path in the change, at least one covering
  frozen spec must already exist with `status: frozen` at the base
  revision. A spec introduced in the same change as the path it covers
  is not sufficient.
- Property: if a continuous-integration workflow document exists or is
  changed, it must check out full git history and invoke the merge-gate
  checker and the test runner. Removing or skipping that invocation is
  a violation.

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

  Scenario: Digit-only content_hash stays a string
    Given a frozen spec whose content_hash is sixty-four decimal digits
    When frontmatter is parsed
    Then content_hash is a string

Feature: Append-only artifacts

  Scenario: New intent file
    Given a changed path intents/new.md with status added
    When the append-only check runs
    Then the verdict includes no append-only violations

  Scenario: Edited spec file
    Given a changed path specs/merge-gates.v1.md with status modified
    When the append-only check runs
    Then the verdict fails

Feature: Comparison base

  Scenario: Pull request uses target branch
    Given a pull-request event whose target branch is main
    When the base is detected
    Then the base is the main branch on the origin remote

  Scenario: Push uses the before revision
    Given a push event whose before revision is an ancestor of HEAD
    When the base is detected
    Then the base is that before revision

  Scenario: Branch tip equals origin/main
    Given HEAD and origin/main resolve to the same commit
    And HEAD has a first parent
    When the base is detected
    Then the base is the first parent of HEAD

  Scenario: Missing base fails closed
    Given no explicit base and no resolvable ancestor
    And the local opt-out is not set
    When all gates run
    Then the verdict fails with a missing-base error

Feature: Gated paths require coverage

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

  Scenario: Workflow and skill changes require coverage
    Given no frozen spec covers .github/workflows/ci.yml
    And a changed path .github/workflows/ci.yml
    When the coverage check runs
    Then the verdict fails

  Scenario: Documentation is exempt
    Given a changed path README.md
    When the coverage check runs
    Then the verdict includes no coverage violations

Feature: Covering spec must preexist

  Scenario: Spec frozen only in the same change
    Given a gated path changed versus the base
    And the only covering spec was added in that same change
    When the precedence check runs
    Then the verdict fails

  Scenario: Spec already frozen on the base
    Given a gated path changed versus the base
    And a covering spec is frozen at the base revision
    When the precedence check runs
    Then the verdict includes no precedence violations

Feature: CI workflow must keep merge gates

  Scenario: Gate step removed
    Given .github/workflows/ci.yml exists
    And it does not invoke the merge-gate checker
    When the workflow integrity check runs
    Then the verdict fails
```

## Open questions
