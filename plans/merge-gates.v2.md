---
id: plan-merge-gates-v2
spec: specs/merge-gates.v2.md
spec_version: 2
baseline_ref: main
status: committed
---

# Plan for merge-gates v2

## Coverage map

| Spec scenario or invariant | Task id |
|----------------------------|---------|
| Digit-only content_hash stays a string | T01 |
| PR / push / HEAD==origin/main base detection | T02 |
| Missing base fails closed; local opt-out | T03 |
| Workflow, skill, packaging paths require coverage | T04 |
| README exempt | T04 |
| Spec must be frozen on the base | T05 |
| CI workflow must keep merge gates | T06 |
| Packaging install / SPDX license | T07 (no gate-script change) |

## Tasks

### T01 — Hash scalars stay strings

- **Trace:** Digit-only content_hash stays a string
- **Interface:** `_scalar(value)`
- **Failing test:** all-digit 64-character hash parses as `str`
- **Done when:** existing short integers still parse as `int`

### T02 — detect_base

- **Trace:** Comparison base scenarios
- **Interface:** `detect_base(root)`
- **Failing test:** PR uses origin/{GITHUB_BASE_REF}; push uses
  GATES_PUSH_BEFORE; when origin/main == HEAD, use HEAD~1; missing
  history returns None

### T03 — Fail closed

- **Trace:** Missing base fails closed
- **Interface:** `run_all(root)` / `main`
- **Failing test:** no base and no opt-out exits non-zero; `--allow-missing-base`
  skips diff gates locally

### T04 — Widened coverage

- **Trace:** Gated paths require coverage
- **Interface:** `is_implementation_path` / `check_implementation_coverage`
- **Failing test:** workflow, skills, pyproject require a covering spec;
  README does not

### T05 — Spec precedes implementation

- **Trace:** Covering spec must preexist
- **Interface:** `check_spec_frozen_on_base(root, changed, base)`
- **Failing test:** covering spec added in the same change fails; spec
  present on base passes

### T06 — Workflow integrity

- **Trace:** CI workflow must keep merge gates
- **Interface:** `check_workflow_integrity(root)`
- **Failing test:** missing check_gates.py invocation fails; intact
  workflow passes

### T07 — Install

- **Trace:** packaging (out of script, required for CI)
- **Steps:** empty setuptools packages; SPDX `license = "MIT"`;
  `pip install -e ".[dev]"` succeeds
