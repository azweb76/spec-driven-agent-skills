---
id: plan-merge-gates-v1
spec: specs/merge-gates.v1.md
spec_version: 1
baseline_ref: main
status: committed
---

# Plan for merge-gates v1

## Coverage map

| Spec scenario or invariant | Task id |
|----------------------------|---------|
| Skill document shape (well-formed / name mismatch) | T01 |
| Description length invariant | T01 |
| Frozen spec hash matches / body edit | T02 |
| content_hash field does not affect digest | T02 |
| Frozen spec must declare covers | T02 |
| Append-only add vs modify/delete/rename | T03 |
| Implementation coverage and uncovered path | T04 |
| CLI hash and skills failure | T05 |

## Tasks

### T01 — Skill frontmatter

- **Trace:** Skill document shape; name and description invariants
- **Interface:**
  - `parse_frontmatter(text) -> (fields, raw, body)`
  - `check_skills(root) -> list[str]`
- **Failing test:**
  - File: `tests/test_check_gates.py`
  - Assert: name mismatch yields an error; valid skill yields none
- **Steps:**
  1. Add the failing tests on the green baseline.
  2. Confirm they fail for the asserted reason.
  3. Write the minimum parser and skill check to pass.
  4. Run the relevant tests; stop green.
- **Done when:** skill tests pass and no other tests regress.
- **Timebox:** 2–5 minutes

### T02 — Canonical hash

- **Trace:** Frozen spec hash scenarios and hash invariants
- **Interface:**
  - `hash_spec(text) -> str`
  - `check_frozen_hashes(root) -> list[str]`
- **Failing test:**
  - File: `tests/test_check_gates.py`
  - Assert: digest ignores `content_hash` line; body change changes digest;
    mismatch is reported; empty covers on a frozen spec fails
- **Steps:** add failing tests, confirm red, implement, green.
- **Done when:** hash tests pass.
- **Timebox:** 2–5 minutes

### T03 — Append-only

- **Trace:** Append-only artifacts
- **Interface:**
  - `check_append_only(name_status) -> list[str]`
- **Failing test:**
  - Assert: adds under intents pass; modify/delete/rename fail
- **Steps:** add failing tests, confirm red, implement, green.
- **Done when:** append-only tests pass.
- **Timebox:** 2–5 minutes

### T04 — Coverage

- **Trace:** Implementation requires coverage
- **Interface:**
  - `check_implementation_coverage(root, changed_files) -> list[str]`
- **Failing test:**
  - Assert: `scripts/` change with covering frozen spec passes; `src/app.py`
    without a covering spec fails; README changes skip the check
- **Steps:** add failing tests, confirm red, implement, green.
- **Done when:** coverage tests pass.
- **Timebox:** 2–5 minutes

### T05 — CLI

- **Trace:** Verdict output; spec digest as SHA-256 hex
- **Interface:**
  - `main(argv) -> int`
- **Failing test:**
  - Assert: `hash` prints the digest; `skills` on a bad tree exits 1
- **Steps:** add failing tests, confirm red, implement, green.
- **Done when:** CLI tests pass.
- **Timebox:** 2–5 minutes
