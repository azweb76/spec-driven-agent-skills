---
id: skill-markdown-format
version: 1
status: draft
intent: null
supersedes: null
frozen_at: null
content_hash: null
covers:
  - skills/**
risk_heuristics:
  - skill definitions constrain other agents
  - parses structured markdown / YAML
---

# Draft spec — skill documents that constrain agents

Backfilled by `ai-native-bootstrap` risk scan. **Not frozen.** Do not
implement new product behavior from this file.

## Observed behavior (from names, comments, or tests only)

- Each skill is a directory with `SKILL.md`.
- Frontmatter includes `name` and `description`.
- Merge gates already require name/directory match and a long description.

## Open questions

- Must every skill include Purpose, Inputs, Outputs, Owned artifact, Hard
  rules, Procedure, Templates, and Exit/handoff sections?
- Are additional frontmatter fields (`license`, `compatibility`) required?
- What is the failure mode when a template path in a skill 404s?

## Scenarios

```gherkin
Feature: unknown — do not freeze
```
