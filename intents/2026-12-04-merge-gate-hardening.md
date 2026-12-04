---
id: intent-merge-gate-hardening
title: Make merge gates fail closed on real CI events
date: 2026-12-04
status: committed
author: human
supersedes: null
---

# Make merge gates fail closed on real CI events

## Why now

An independent review showed the merge-gate checker can pass while
comparing a branch to itself, skip coverage for workflow and skill
changes, and treat a missing git base as success. CI also cannot
install the pack because of setuptools package discovery.

## Who is in pain

Maintainers who believe a green gate job means the constitution held.

## Outcome

On a push or pull request, the checker diffs a real ancestor (push
before-SHA or pull-request base), fails when that ancestor cannot be
resolved, requires a frozen covering spec for workflow, skill, packaging,
and gate-script changes, and rejects a covering spec that first appears
in the same change as the code it covers.

## Out of scope

Mechanically enforcing author/auditor isolation or that a human wrote
the failing test first. Those remain process rules.

## Signals of success

- A push whose tip equals origin/main still diffs the pushed commits.
- Missing base fails the gate job.
- Weakening or removing the CI gate step fails.
- `pip install -e ".[dev]"` succeeds.
