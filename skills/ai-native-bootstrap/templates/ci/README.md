# CI templates

Copy into a bootstrapped repository:

1. `scripts/check_gates.py` from this skill pack's `scripts/check_gates.py`
   (canonical implementation).
2. `tests/test_check_gates.py` from this pack.
3. `.github/workflows/ci.yml` from `workflow.yml` in this folder.

The workflow must run tests and `python scripts/check_gates.py` with full
git history (`fetch-depth: 0`) so append-only checks can diff against the
base branch.
