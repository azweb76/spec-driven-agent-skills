---
id: title-slug
version: 2
status: frozen
intent: intents/2026-03-01-url-safe-titles.md
supersedes: specs/title-slug.v1.md
frozen_at: 2026-03-02
content_hash: 1695d347c6632135eace0a94b2a2d2bf1295df61efd94701ab1bd98e4db4277e
covers:
  - src/slug.py
---

# Title slug

## In scope

- Mapping a title string to a URL-path-safe slug.
- Rejecting titles that contain no slug characters after normalization.

## Out of scope

- Uniqueness when two titles share a slug.
- Persistence, HTTP, or id allocation.

## Inputs

| Name | Constraints |
|------|-------------|
| title | A Unicode string |

## Outputs

| Name | Constraints |
|------|-------------|
| slug | Lowercase ASCII `[a-z0-9]` with single hyphens as separators; no leading or trailing hyphen |
| rejection | Empty and whitespace-only titles, and titles that normalize to no `[a-z0-9]`, are rejected |

## Invariants

- Property: for any two titles that differ only by ASCII case, the slug is
  identical.
- Property: the slug contains no characters outside `[a-z0-9-]`.
- Property: the slug does not contain `--`.
- Property: the slug does not start or end with `-`.
- Property: letters are interpreted after Unicode NFKD compatibility
  decomposition; combining marks are then dropped. `"Été"` and `"ete"`
  share a slug.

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

  Scenario: Empty title
    Given the title ""
    When the slug is produced
    Then the title is rejected

  Scenario: Whitespace only
    Given the title "   "
    When the slug is produced
    Then the title is rejected

  Scenario: Accented letters
    Given the title "Été"
    When the slug is produced
    Then the slug is "ete"
```

## Open questions
