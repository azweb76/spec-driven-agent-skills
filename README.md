# spec-driven-agent-skills

A skill pack for AI-native coding agents that implements a **strict
spec-driven development** workflow. Each skill is a Claude Code / Cursor
skill: `skills/<name>/SKILL.md` with YAML frontmatter and templates beside
it.

Agents do not start at the code. They start at a human intent, freeze
acceptance criteria, slice a plan, implement with TDD in isolation, then
audit against the spec — never against the builder's memory.

## Philosophy

### Intent vs spec vs plan

| Artifact | Question it answers | Who writes it | Forbidden content |
|----------|---------------------|---------------|-------------------|
| **Intent** | Why this, and what outcome? | Human only | Acceptance tables, tasks, file paths |
| **Spec** | What is pass vs fail? | Human or a **separate** frozen model | File paths, line numbers, how-to |
| **Plan** | In what 2–5 minute slices? | Planner that may quote the spec | New acceptance criteria |

Tests are evidence that a slice was built. They are not a substitute for a
spec. Self-authored tests cannot be the sole merge gate.

### Append-only artifact chain

```
intent vN  →  spec vN (frozen)  →  plan vN  →  implementation  →  audit
                 ↑                                      |
                 +-------- return-to-spec --------------+
```

Once a file is committed under `intents/`, `specs/`, `plans/`, or `audits/`,
it is never edited. A new meaning is a **new file**. A successor spec
declares `supersedes: specs/<id>.vN.md` and gets its own `content_hash`.
The old spec remains frozen so audits and plans stay honest about what they
saw.

Later skills **cannot** modify artifacts owned by earlier skills. That is
not etiquette; it is how you stop a builder from silently widening the
contract they are graded on.

### Why each skill is read-only on earlier artifacts

- **intent-capture** — the implementing model will "clarify" a human's words
  into the design it already wants. Intents are therefore human-owned and
  immutable to models.
- **spec-authoring** — if the builder writes the spec, the spec will match
  the code that was going to be written anyway. Specs are authored without
  the builder's session.
- **planning** — rewriting the spec inside a plan smuggles requirements past
  freeze and hash.
- **implementation** — patching the spec when a test is inconvenient is how
  TDD dies.
- **audit** — if the auditor sees the builder's chat, it grades intent, not
  behavior. It gets the frozen spec and the diff only. When required
  behavior is missing, the fix is a **new spec version**, not a quiet patch.

`ai-native-bootstrap` runs **once** per repository, before the chain.

### Skill order

```mermaid
flowchart LR
  B[ai-native-bootstrap\nonce] --> I[intent-capture]
  I --> S[spec-authoring]
  S --> P[planning]
  P --> M[implementation]
  M --> A[audit]
  A -->|return-to-spec| S
  A -->|reject-implementation| M
  A -->|pass| G[merge gates]
```

## Skills

| Skill | Owns | Next input |
|-------|------|------------|
| [`intent-capture`](skills/intent-capture/SKILL.md) | `intents/` | spec-authoring |
| [`spec-authoring`](skills/spec-authoring/SKILL.md) | `specs/` | planning |
| [`planning`](skills/planning/SKILL.md) | `plans/` | implementation |
| [`implementation`](skills/implementation/SKILL.md) | task branch / worktree | audit |
| [`audit`](skills/audit/SKILL.md) | `audits/` | spec-authoring or merge |
| [`ai-native-bootstrap`](skills/ai-native-bootstrap/SKILL.md) | scaffold, CI, constitution | intent-capture |

## Install

This repository is a **Claude Code plugin marketplace**, a **Codex plugin
marketplace**, and a **skill collection** (`skills/<name>/SKILL.md`). All
six skills live in one `skills/` tree; there are no duplicate copies.

Marketplace name: **`spec-driven-agent-skills`**. Plugin name:
**`spec-driven-agent-skills`**. After install, run `ai-native-bootstrap`
**once** on the target repo, then start every change at `intent-capture`.

### Claude Code (plugin marketplace)

In a session:

```text
/plugin marketplace add azweb76/spec-driven-agent-skills
/plugin install spec-driven-agent-skills@spec-driven-agent-skills
```

From a terminal:

```bash
claude plugin marketplace add azweb76/spec-driven-agent-skills
claude plugin install spec-driven-agent-skills@spec-driven-agent-skills
```

Claude Code discovers each `skills/<name>/SKILL.md` (frontmatter `name` and
`description`) from the plugin root.

### Codex CLI (plugin marketplace)

```bash
codex plugin marketplace add azweb76/spec-driven-agent-skills
codex plugin marketplace add azweb76/spec-driven-agent-skills --ref main
codex plugin add spec-driven-agent-skills@spec-driven-agent-skills
```

The Codex catalog is `.agents/plugins/marketplace.json`. The plugin
manifest is `.codex-plugin/plugin.json` with `"skills": "./skills/"`.

### APM (Agent Package Manager)

Install the whole collection into detected harnesses:

```bash
apm install azweb76/spec-driven-agent-skills
```

Pin a git ref (`#<ref>` is a tag, branch, or SHA):

```bash
apm install azweb76/spec-driven-agent-skills#main
```

Install one skill:

```bash
apm install azweb76/spec-driven-agent-skills --skill intent-capture
```

Declare it in a project's `apm.yml`:

```yaml
dependencies:
  apm:
    - git: azweb76/spec-driven-agent-skills
      ref: main
      skills:
        - intent-capture
        - spec-authoring
        - planning
        - implementation
        - audit
        - ai-native-bootstrap
      targets: [claude, codex, cursor]
```

Register this repo as an APM marketplace, then install the plugin by name:

```bash
apm marketplace add azweb76/spec-driven-agent-skills
apm install spec-driven-agent-skills@spec-driven-agent-skills
```

Pin the catalog with `#ref` or `--ref` (for example
`apm marketplace add azweb76/spec-driven-agent-skills#main`).

Codex native registration (user scope, Codex CLI 0.163.0+):

```bash
apm install -g azweb76/spec-driven-agent-skills --target codex
```

### Manual copy (Claude Code, Cursor, Codex skills dirs)

Project-local Claude Code:

```bash
mkdir -p .claude/skills
cp -R skills/* .claude/skills/
```

User-global Claude Code:

```bash
mkdir -p ~/.claude/skills
cp -R /path/to/spec-driven-agent-skills/skills/* ~/.claude/skills/
```

Project-local Cursor:

```bash
mkdir -p .cursor/skills
cp -R skills/* .cursor/skills/
```

User-global Cursor:

```bash
mkdir -p ~/.cursor/skills
cp -R /path/to/spec-driven-agent-skills/skills/* ~/.cursor/skills/
```

## Dogfooding

This pack follows its own rules:

- [`AGENTS.md`](AGENTS.md) — first file an agent reads
- [`CONSTITUTION.md`](CONSTITUTION.md) — non-negotiables
- [`intents/2026-12-04-merge-gates.md`](intents/2026-12-04-merge-gates.md)
- [`specs/merge-gates.v1.md`](specs/merge-gates.v1.md) (frozen; superseded)
- [`specs/merge-gates.v2.md`](specs/merge-gates.v2.md) (frozen)
- [`plans/merge-gates.v1.md`](plans/merge-gates.v1.md)
- Gate script: [`scripts/check_gates.py`](scripts/check_gates.py)
- CI: [`.github/workflows/ci.yml`](.github/workflows/ci.yml)

A complete walkthrough of one feature, including an audit finding that
produced a new spec version, lives in [`examples/title-slug/`](examples/title-slug/).

## What CI actually enforces

Merge gates (`scripts/check_gates.py`) check skill frontmatter, frozen
spec hashes, append-only artifacts, coverage for gated paths, that a
covering spec already exists on the git base, and that `.github/workflows/ci.yml`
still runs pytest and the checker with `fetch-depth: 0`.

They do **not** enforce:

- tests written before production code (TDD-first)
- spec author isolated from the builder
- auditor isolated from the builder's session

Those remain constitution and skill instructions. Gated paths are
`scripts/`, `src/`, `skills/`, `.github/workflows/`, and `pyproject.toml`.
Pure docs (`README.md`, `DESIGN.md`, `LICENSE`, `CONSTITUTION.md`,
`AGENTS.md`, `examples/`, `tests/`) are exempt from coverage.

On a push, pass `GATES_PUSH_BEFORE` (GitHub `github.event.before`) so the
diff is the pushed commits. A missing base fails the job. Locally you may
pass `--allow-missing-base`; that flag is ignored when `GITHUB_ACTIONS=true`.

## Local checks

```bash
python -m pip install -e ".[dev]"
python -m pytest
python scripts/check_gates.py
python scripts/check_gates.py hash specs/merge-gates.v2.md
```

Requires Python 3.11+. The editable install needs setuptools 77+ (declared
in `[build-system]`) and empty `[tool.setuptools] packages` so skill
directories are not treated as Python packages.

## License

MIT © 2026 Dan Clayton
