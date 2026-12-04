---
id: title-slug
version: 1
status: frozen
intent: intents/2026-03-01-url-safe-titles.md
supersedes: null
frozen_at: 2026-03-01
content_hash: cd9164249e1937cdde870764b102f9bb1d415234f4942633ae9de5211631f3ab
covers:
  - src/slug.py
---

# Title slug

## In scope

- Mapping a title string to a URL-path-safe slug.

## Out of scope

- Uniqueness when two titles share a slug.
- Persistence, HTTP, or id allocation.

## Inputs

| Name | Constraints |
|------|-------------|
| title | A string of printable characters |

## Outputs

| Name | Constraints |
|------|-------------|
| slug | Lowercase ASCII `[a-z0-9]` with single hyphens as separators; no leading or trailing hyphen |

## Invariants

- Property: for any two titles that differ only by ASCII case, the slug is
  identical.
- Property: the slug contains no characters outside `[a-z0-9-]`.
- Property: the slug does not contain `--`.
- Property: the slug does not start or end with `-`.

## Scenarios

```gherkin
Feature: URL-safe titles

  Scenario: Simple phrase
    Given the title "Hello World"
    When the slug is produced
    Then the slug is "hello-world"

  Scenario: Punctuation
    Given the title "Hello, world!"
    When the slug is produced
    Then the slug is "hello-world"

  Scenario: Internal hyphen collapse
    Given the title "hello -- world"
    When the slug is produced
    Then the slug is "hello-world"
```

## Open questions
