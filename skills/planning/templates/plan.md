---
id: plan-<spec-id>-v<N>
spec: specs/<id>.v<N>.md
spec_version: <N>
baseline_ref: <git ref with green tests>
status: committed
---

# Plan for <spec id> v<N>

## Coverage map

| Spec scenario or invariant | Task id |
|----------------------------|---------|
| <scenario title> | T01 |

## Tasks

### T01 — <short name>

- **Trace:** <scenario titles>
- **Interface:**
  - `<name>(<args>) -> <return>`
- **Failing test:**
  - File (solution space): `<path>`
  - Assert: <exact assertion>
- **Steps:**
  1. Add the failing test on the green baseline.
  2. Confirm it fails for the asserted reason.
  3. Write the minimum code to pass.
  4. Run the relevant tests; stop green.
- **Done when:** the named test passes and no other tests regress.
- **Timebox:** 2–5 minutes

### T02 — <short name>

- **Trace:**
- **Interface:**
- **Failing test:**
- **Steps:**
- **Done when:**
- **Timebox:** 2–5 minutes
