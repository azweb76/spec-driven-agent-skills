# Implementation note (v1)

- Baseline: green `main`.
- Worktrees: `impl/title-slug-v1/T01`, then T02, then T03, each a fresh
  subagent. T02/T03 branched from the previous green task branch.
- TDD: each assertion was observed failing before production code for that
  behavior was written. No restarts were required.

Resulting behavior (see diff summary): ASCII lowercasing, non `[a-z0-9]`
mapped to separators, hyphen collapse, strip edge hyphens.

Not implemented (not in spec v1): empty titles, Unicode letters.
