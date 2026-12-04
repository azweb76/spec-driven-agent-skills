---
id: audit-title-slug-v2-2026-03-02T16
spec: specs/title-slug.v2.md
diff_range: impl/title-slug-v1/T03...impl/title-slug-v2/T03
verdict: pass
auditor: subagent
human_sampled: true
---

# Audit — title-slug v2

## Inputs used

- Spec: `specs/title-slug.v2.md` (hash verified: yes — example digest)
- Diff: v1 implementation plus NFKD + rejection
- Builder session: **not used**

## Spec compliance

| Scenario or invariant | Result | Evidence in diff |
|-----------------------|--------|------------------|
| Simple phrase | pass | retained tests |
| Punctuation | pass | retained tests |
| Hyphen collapse | pass | retained tests |
| Empty title | pass | rejection tests |
| Whitespace only | pass | rejection tests |
| Accented letters | pass | `Été` → `ete` |
| NFKD property | pass | normalize then strip marks |

## Code quality

- Structure: normalize, then the v1 pipeline, then reject empty.
- Maintainability: rejection is explicit; no empty-string sentinel.
- Security: still no injection surface; rejection avoids empty path
  segments.

## Judgment calls (human sample)

- Hyphen vs underscore: v1 already forbade characters outside `[a-z0-9-]`.
  No new product choice. Human sampled and agreed.

## Required spec changes (if verdict is return-to-spec)

- none

## Verdict

`pass`
