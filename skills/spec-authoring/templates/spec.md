---
id: <id>
version: 1
status: draft
intent: intents/<utc-date>-<slug>.md
supersedes: null
frozen_at: null
content_hash: null
covers: []
---

# <Outcome in problem-space language>

## In scope

- <behavior>

## Out of scope

- <behavior>

## Inputs

| Name | Constraints |
|------|-------------|
| <input> | <type/range/format in domain terms> |

## Outputs

| Name | Constraints |
|------|-------------|
| <output> | <observable result> |

## Invariants

- Property: <holds for every in-scope input>
- Property: <holds for every in-scope input>

## Scenarios

```gherkin
Feature: <capability>

  Scenario: <happy path>
    Given <precondition>
    When <action>
    Then <observable result>

  Scenario: <edge>
    Given <precondition>
    When <action>
    Then <observable result>

  Scenario: <rejection>
    Given <precondition>
    When <action>
    Then <observable rejection>
```

## Open questions

- <none, or freeze is forbidden>
