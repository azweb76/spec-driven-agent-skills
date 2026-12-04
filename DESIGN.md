# Design: spec-driven agent skills

This document summarizes the design conversation behind an AI-native
software development workflow. It records the problem, the six-skill
chain, the distinctions that keep the spec honest, and why existing
tooling does not close the loop.

## 1. The core problem

AI systems now write, read, and review code — including code in languages
the organization's developers do not know. When that happens, **organizational
reasoning about systems decays**. People can no longer explain why a change
is correct; they can only glance at it. Review becomes vibes-based sign-off:
a feeling that the diff looks plausible, not a check against agreed behavior.

The failure is not that models write imperfect code. It is that the
organization loses a shared, testable account of what “done” means.

## 2. The proposed solution

A **six-skill append-only chain**. Each skill's output is the next skill's
primary input; later skills also read the frozen spec (planning quotes it,
implementation is graded against it, audit receives spec plus diff).
**No skill may modify an artifact owned by an earlier skill.** A change in
meaning is a new versioned file, never an in-place edit.

| Order | Skill | Role |
|------:|-------|------|
| 0 | Bootstrap | Once per repo |
| 1 | Intent capture | Human why / what |
| 2 | Spec authoring | Pass/fail acceptance criteria |
| 3 | Planning | Tiny tasks from a frozen spec |
| 4 | Implementation | TDD, isolated builders |
| 5 | Audit | Spec + diff, not session history |

### Intent capture

A human writes the raw **why** and **what** as a plain file. Builders may
read it. They must not edit it.

### Spec authoring

Done by a human or a **frozen upstream model that never sees the builder's
context**. It turns intent into pass/fail acceptance criteria. Specs live
in the **problem space**: inputs, outputs, invariants, edge cases. They
contain no file paths, line numbers, or implementation details.

### Planning

Slices the frozen spec into **2–5 minute** tasks. The plan may reference
the spec. It never rewrites it.

### Implementation

**TDD is required by the constitution and by skill instructions, not by a
mechanical CI check.** CI cannot tell whether a failing test existed before
production code. A **fresh subagent** per task is likewise a process rule.
**CI merge gates** (tests plus `scripts/check_gates.py`) are the automated
merge checks; they do not replace audit or human sampling.

### Audit

A **separate reviewer model** is instructed to receive **the frozen spec
and the diff**, never session history. Isolation of author and auditor is
a process rule; the gate script does not verify who wrote the spec or the
audit. A **human samples** for judgment calls no test can express.

### Bootstrap (once per repo)

Scaffolds the directory layout (`intents/`, `specs/`, `plans/`, `audits/`),
CI merge gates, `AGENTS.md`, and a **constitution** of non-negotiables:

- spec-first
- no self-authored tests as the sole gate
- append-only artifacts

It also **backfills draft specs** for the highest-risk modules.

```mermaid
flowchart TB
  B[Bootstrap — once] --> I[Intent capture]
  I --> S[Spec authoring]
  S --> P[Planning]
  P --> M[Implementation]
  M --> A[Audit]
  A -->|pass| CI[CI merge gate]
  A -->|behavior gap: feedback edge| S
```

The **feedback edge** returns audit findings to spec authoring, not to a
silent code patch. The constitution stays the source of truth.

## 3. Key distinctions

### Goal vs spec

A **goal** is directional. A **spec** is intent translated into something
testable. Backlog items are intents. Specs are written only when an item
rises to the top.

### ADR vs acceptance test

An **ADR** captures **why** (reasoning, rejected alternatives). An
**acceptance test** enforces **what** (pass/fail behavior). Both are
needed.

### Spec compliance vs code review

**Spec review** is pass/fail: does behavior match the acceptance criteria?
**Code review** is judgment: security, performance, maintainability.

### The independence rule

The thing defining success must not be the thing being measured. The spec
author must be **outside the builder's loop**.

### Feedback edge

Review findings go to the **spec first**, not the code. That keeps the
constitution as the source of truth.

## 4. Tooling research

Existing tools enforce **process**. They do not enforce **truth**: a spec
authored outside the builder's loop.

| Tool | What it is | Notable properties |
|------|------------|--------------------|
| **Superpowers** | Methodology enforcer | Hard TDD gates; per-task subagent review; roughly 3–4× token cost; design-doc-plus-plan indirection risk |
| **OpenSpec** | Spec lifecycle tool | Living delta specs; brownfield-friendly; no TDD enforcement |
| **GitHub Spec Kit** | Specify/implement loop | Constitution / specify / clarify / plan / tasks / implement |
| **Google's Elephant–Goldfish model** | Split-context drafting | A deep-context drafter plus stateless stress-testing subagents |

**Conclusion:** these enforce process but not truth. The
spec-from-outside-the-loop problem remains unsolved by all of them.

## 5. The review gap

Superpowers reviews against the **plan's restatement of the design**, not
a **human-reviewed spec verbatim**.

The recommended fix is inserting a **human-approved spec file** between
brainstorming and planning — which is the spec-authoring skill in this
chain.
