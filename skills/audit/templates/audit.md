---
id: audit-<spec-id>-v<N>-<stamp>
spec: specs/<id>.v<N>.md
diff_range: <baseline>...<head>
verdict: pass
auditor: subagent
human_sampled: false
---

# Audit — <spec id> v<N>

## Inputs used

- Spec: `specs/<id>.v<N>.md` (hash verified: yes/no)
- Diff: `<range>`
- Builder session: **not used**

## Spec compliance

| Scenario or invariant | Result | Evidence in diff |
|-----------------------|--------|------------------|
| <title> | pass / fail / untested | <file or test name> |

## Code quality

- Structure:
- Maintainability:
- Security:

## Judgment calls (human sample)

- <call, or "none">

## Required spec changes (if verdict is return-to-spec)

- Gap: <what the spec must say>
- Why code-first is forbidden: <one sentence>

## Verdict

`<pass | reject-implementation | return-to-spec>`
