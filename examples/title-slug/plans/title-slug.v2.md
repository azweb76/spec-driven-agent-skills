---
id: plan-title-slug-v2
spec: specs/title-slug.v2.md
spec_version: 2
baseline_ref: impl/title-slug-v1/T03
status: committed
---

# Plan for title-slug v2

## Coverage map

| Spec scenario or invariant | Task id |
|----------------------------|---------|
| v1 scenarios still required | T01 |
| Empty title rejected | T02 |
| Whitespace only rejected | T02 |
| Accented letters via NFKD | T03 |

## Tasks

### T01 — Regression of v1

- **Trace:** Simple phrase, punctuation, hyphen collapse
- **Interface:** `slugify(title: str) -> str` (rejection via error)
- **Failing test:** existing v1 tests must remain red if broken; add no
  production change in this task unless they fail.
- **Steps:** run v1 tests on the new spec branch; they should still pass.
- **Done when:** v1 assertions pass.
- **Timebox:** 2–5 minutes

### T02 — Reject empty

- **Trace:** Empty title; whitespace only
- **Interface:** `slugify` raises a domain rejection (empty result forbidden)
- **Failing test:** empty and whitespace-only titles are rejected
- **Steps:** failing tests, red, minimum code, green.
- **Done when:** both rejection scenarios pass.
- **Timebox:** 2–5 minutes

### T03 — NFKD letters

- **Trace:** Accented letters invariant
- **Interface:** same `slugify`
- **Failing test:** `slugify("Été") == "ete"`
- **Steps:** failing test, red, decompose then existing ASCII path, green.
- **Done when:** accented scenario passes and T01–T02 still pass.
- **Timebox:** 2–5 minutes
