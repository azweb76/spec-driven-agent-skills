---
id: audit-title-slug-v1-2026-03-02T10
spec: specs/title-slug.v1.md
diff_range: baseline...impl/title-slug-v1/T03
verdict: return-to-spec
auditor: subagent
human_sampled: true
---

# Audit — title-slug v1

## Inputs used

- Spec: `specs/title-slug.v1.md` (hash verified: yes — example digest)
- Diff: `baseline...impl/title-slug-v1/T03`
- Builder session: **not used**

## Spec compliance

| Scenario or invariant | Result | Evidence in diff |
|-----------------------|--------|------------------|
| Simple phrase | pass | `test_simple_phrase` |
| Punctuation | pass | `test_punctuation` |
| Internal hyphen collapse | pass | `test_hyphen_collapse` |
| Case invariance | pass | `test_case_invariant` |
| Only `[a-z0-9-]` | pass | implementation loop |
| No `--` | pass | collapse loop |
| No edge hyphen | pass | `strip("-")` |

## Code quality

- Structure: one function, linear, readable.
- Maintainability: magic range checks are fine at this size.
- Security: no injection surface; empty output may surprise URL builders.

## Judgment calls (human sample)

- Empty title yields an empty slug. The spec's input table says "a string of
  printable characters" but does not say whether empty is in scope. Putting
  an empty token in a URL path is a product decision no unit test can make.
- `"Été"` becomes `"t"` because non-ASCII letters are treated as separators.
  Authors who type accented titles may believe the intent's "vaguely
  readable" signal is failed. The spec never mentioned letters outside
  ASCII.

## Required spec changes (if verdict is return-to-spec)

- Gap: empty and whitespace-only titles must be accepted or rejected
  explicitly.
- Gap: non-ASCII letters must be specified (reject, strip, or decompose).
- Why code-first is forbidden: choosing either behavior in code would mint
  acceptance criteria the frozen spec does not contain.

## Verdict

`return-to-spec`
