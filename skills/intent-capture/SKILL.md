---
name: intent-capture
description: Use when a human is recording the raw why and what of a desired outcome in markdown under intents/ before any spec, plan, or code. Do not use for acceptance criteria, task breakdown, implementation, or editing an existing intent.
---

# Intent capture

## Purpose

Record the outcome a human cares about in their own words. Capture **why**
the change exists and **what** success looks like from the user's point of
view. Do not capture how to build it.

The implementing model may **read** an intent. It must **never edit** one.
Only a human (or a human-directed paste of their words) writes files under
`intents/`.

## Inputs

- A human's raw statement of need: conversation, issue, voice note transcript,
  or a filled template.
- Optional: links to prior intents this one replaces (new file, never an edit).

## Outputs

- One new markdown file: `intents/<utc-date>-<slug>.md`
- If the human changes their mind after commit, a **new** intent file that
  declares `supersedes: intents/<previous>.md`. The previous file stays.

## Owned artifact

`intents/*.md` — human-owned, append-only after commit, read-only to every
later skill.

## Hard rules

1. Write outcome and motivation, not modules, APIs, file paths, or libraries.
2. No acceptance criteria tables, Gherkin, or test names. That is spec-authoring.
3. No task lists. That is planning.
4. Models must not open an intent in an editor to "clean it up," rephrase it,
   or add inferred requirements.
5. One intent per outcome. Split unrelated wants into separate files.
6. Do not mention line numbers, existing functions, or commit SHAs.

## Procedure

1. Confirm you are a human author (or pasting unedited human text). If you are
   an implementing model asked to "draft an intent from the codebase," refuse
   and ask the human to write it.
2. Copy `templates/intent.md` into `intents/`.
3. Fill `Why now`, `Who is in pain`, `Outcome`, `Out of scope`, and
   `Signals of success` in plain language.
4. Keep `Out of scope` honest. If the human does not know, write "unknown."
5. Commit only that new file. Do not bundle specs, plans, or code.

## Templates

Use [templates/intent.md](templates/intent.md).

## Exit / handoff

The intent is ready for `spec-authoring` when:

- The file exists under `intents/` and the human accepts it as theirs.
- A reader who never saw the conversation can explain the desired outcome.
- There is no implementation advice in the file.

Handoff payload: the intent path only.
