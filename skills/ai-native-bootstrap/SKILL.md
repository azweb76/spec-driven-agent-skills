---
name: ai-native-bootstrap
description: Use once per repository to scaffold the spec-driven workflow — intents/specs/plans/audits dirs, merge-gate CI, AGENTS.md, constitution, and draft specs for the highest-risk existing modules. Do not use for feature work, daily planning, or re-running on a repo that is already bootstrapped.
---

# AI-native bootstrap

## Purpose

Run **once** on a repository to install the spec-driven chain. After this
skill, every later change starts at `intent-capture` (or spec-authoring when
superseding).

Bootstrap may read the existing tree. It must not invent a frozen spec for
behavior it does not understand. Backfilled specs are **drafts**.

## Inputs

- The current repository (code, tests, CI, history).
- This skill pack's templates.

## Outputs

- Directories: `intents/`, `specs/`, `plans/`, `audits/` (with README files).
- `AGENTS.md` and `CONSTITUTION.md` if missing.
- CI workflow that runs the merge-gate script.
- Gate script and tests (copy from this pack or equivalent).
- Zero or more **draft** specs for high-risk modules (`status: draft`, no
  hash freeze).

## Owned artifact

The scaffold and CI. Not frozen specs (those require spec-authoring). Not
feature code.

## Hard rules

1. Run once. If `CONSTITUTION.md` and `intents/` already exist, stop unless a
   human asked to repair a missing piece — then add files, do not rewrite
   frozen artifacts.
2. Do not freeze backfilled specs. Humans or a frozen spec model freeze them.
3. Do not implement features during bootstrap.
4. Merge gates must encode: tests pass; implementation changes require a
   covering **frozen** spec; committed intent/spec/plan/audit files are
   append-only.
5. `AGENTS.md` must tell any coding agent to read the constitution before
   touching the tree.

## Risk heuristics (draft spec backfill)

Scan the tree and git history. Emit a draft spec (or a stub with open
questions) for a module if **two or more** apply, or if **one critical**
heuristic applies:

**Critical (one is enough)**

- Authentication, authorization, session, or permission checks.
- Cryptography, secret handling, token minting.
- Money, billing, quotas, or inventory decrements.
- Irreversible deletion or data destruction.
- CI / merge-gate / policy code (this script class).

**Strong (count toward two)**

- Parses untrusted input (HTTP bodies, markdown, YAML, filenames, URLs).
- Public network surface (HTTP handlers, webhooks, RPC).
- Concurrency, locking, or caches with invalidation.
- Skill, agent, or workflow definitions that constrain other agents.
- High churn: many commits touching the same path in recent history.
- Little or no automated tests next to a non-trivial module.
- High branching complexity (deep nests, large functions).

Write drafts under `specs/<id>.v1.md` with `status: draft`, `covers` globs,
and `Open questions` listing what a human must decide. Do not guess
acceptance criteria that are not visible in names, comments, or tests.

## Procedure

1. Confirm the repo is not already bootstrapped (or only repair gaps).
2. Create `intents/`, `specs/`, `plans/`, `audits/` from
   [templates/artifact-dir-README.md](templates/artifact-dir-README.md).
3. Write `CONSTITUTION.md` from [templates/CONSTITUTION.md](templates/CONSTITUTION.md)
   if absent.
4. Write `AGENTS.md` from [templates/AGENTS.md](templates/AGENTS.md) if absent.
5. Install the gate script, tests, and GitHub Actions workflow from
   `templates/ci/`.
6. Apply risk heuristics; add draft specs only.
7. Run the gate script and tests; they must pass on the scaffold.
8. Stop. Do not capture intents for the human.

## Templates

- [templates/CONSTITUTION.md](templates/CONSTITUTION.md)
- [templates/AGENTS.md](templates/AGENTS.md)
- [templates/artifact-dir-README.md](templates/artifact-dir-README.md)
- [templates/ci/check_gates.py](templates/ci/check_gates.py) — keep in pack
  root `scripts/check_gates.py` as the canonical copy; this path documents
  what bootstrap installs.
- [templates/draft-spec.md](templates/draft-spec.md)

## Exit / handoff

Bootstrapped when:

- Dirs exist; constitution and `AGENTS.md` exist; CI is wired.
- Gate tests pass.
- Any backfilled specs are drafts.

Handoff: `intent-capture` for the first real change.
