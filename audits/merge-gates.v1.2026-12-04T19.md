---
id: audit-merge-gates-v1-2026-12-04T19
spec: specs/merge-gates.v1.md
diff_range: 02c2b95...HEAD
verdict: pass
auditor: subagent
human_sampled: true
---

# Audit — merge-gates v1

## Inputs used

- Spec: `specs/merge-gates.v1.md` (hash verified: yes)
- Diff: gate script, tests, and workflow versus the empty seed
- Builder session: **not used**

## Spec compliance

| Scenario or invariant | Result | Evidence in diff |
|-----------------------|--------|------------------|
| Well-formed skill | pass | `test_check_skills_ok` |
| Name mismatch | pass | `test_check_skills_name_mismatch` |
| Hash matches | pass | `test_frozen_hash_ok` |
| Body edited after freeze | pass | `test_frozen_hash_mismatch` |
| Hash ignores content_hash field | pass | `test_hash_ignores_content_hash_line` |
| New intent file | pass | `test_append_only_allows_adds` |
| Edited spec file | pass | `test_append_only_rejects_modify_and_delete` |
| Covered script change | pass | `test_coverage_requires_frozen_spec` |
| Uncovered implementation change | pass | `test_coverage_unmatched_path` |

## Code quality

- Structure: pure functions plus a thin CLI; git used only for name-status.
- Maintainability: YAML subset is documented by tests; enough for this pack.
- Security: no network; reads local files; glob matching is fnmatch.

## Judgment calls (human sample)

- Implementation prefixes are only `scripts/` and `src/`. Skills themselves
  are not gated as implementation, so a skill-only change does not require a
  covering frozen spec. That matches "teach agents" vs "change merge
  behavior." Human sampled and agreed.

## Required spec changes (if verdict is return-to-spec)

- none

## Verdict

`pass`
