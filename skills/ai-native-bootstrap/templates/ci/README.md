# CI templates

Copy into a bootstrapped repository:

1. `scripts/check_gates.py` from `check_gates.py` in this folder (keep in
   sync with the pack root `scripts/check_gates.py`).
2. `tests/test_check_gates.py` from this pack.
3. `.github/workflows/ci.yml` from `workflow.yml` in this folder.
4. Merge `pyproject.toml` from this folder: SPDX `license = "MIT"`,
   `setuptools>=77`, and empty `[tool.setuptools] packages` / `py-modules`
   so `pip install -e ".[dev]"` does not treat skill directories as packages.

The workflow must run tests and `python scripts/check_gates.py` with full
git history (`fetch-depth: 0`). On push it passes `github.event.before` as
`GATES_PUSH_BEFORE` so coverage diffs the pushed commits, not `origin/main`
when that ref already equals HEAD.
