---
id: intent-merge-gates
title: Stop merging code that skipped the spec
date: 2026-12-04
status: committed
author: human
supersedes: null
---

# Stop merging code that skipped the spec

## Why now

Agents will ship this pack and then use it on real work. If a pull request
can land production behavior with only self-written tests, the spec is
theater.

## Who is in pain

Maintainers who review agent PRs, and later humans who inherit behavior that
was never agreed.

## Outcome

A change that touches implementation cannot merge unless a frozen spec
covers it, tests pass, skill files are well-formed, and the historical
record of intents, specs, plans, and audits is only added to — never
quietly rewritten.

## Out of scope

Hosting, GitHub permissions, and whether a particular product feature is
a good idea.

## Signals of success

- An implementation-only PR without a covering frozen spec is rejected by
  automation.
- Editing a committed spec file is rejected by automation.
- A maintainer can recompute a frozen spec's hash and get the same digest.

## Notes from the human

Keep the checker small. I would rather a simple, tested script than a
platform.
