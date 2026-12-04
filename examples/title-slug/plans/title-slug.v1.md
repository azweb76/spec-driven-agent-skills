---
id: plan-title-slug-v1
spec: specs/title-slug.v1.md
spec_version: 1
baseline_ref: main
status: committed
---

# Plan for title-slug v1

## Coverage map

| Spec scenario or invariant | Task id |
|----------------------------|---------|
| Simple phrase; case invariance | T01 |
| Punctuation stripped | T02 |
| Hyphen collapse; no leading/trailing hyphen | T03 |

## Tasks

### T01 — Lowercase words joined by hyphen

- **Trace:** Simple phrase; case invariance
- **Interface:** `slugify(title: str) -> str`
- **Failing test:** `assert slugify("Hello World") == "hello-world"` and
  `assert slugify("HELLO WORLD") == slugify("hello world")`
- **Steps:** failing test, confirm red, minimum code, green.
- **Done when:** those assertions pass.
- **Timebox:** 2–5 minutes

### T02 — Drop punctuation

- **Trace:** Punctuation; characters outside `[a-z0-9-]`
- **Interface:** same `slugify`
- **Failing test:** `assert slugify("Hello, world!") == "hello-world"`
- **Steps:** failing test, red, code, green.
- **Done when:** punctuation scenario passes and T01 still passes.
- **Timebox:** 2–5 minutes

### T03 — Collapse hyphens

- **Trace:** Internal hyphen collapse; no `--`; no edge hyphens
- **Interface:** same `slugify`
- **Failing test:** `assert slugify("hello -- world") == "hello-world"`
- **Steps:** failing test, red, code, green.
- **Done when:** collapse scenario passes.
- **Timebox:** 2–5 minutes
