# Example: URL-safe titles, intent through audit

This directory is a **complete sample workflow** for one small feature:
turning a human-readable title into a URL-safe slug. Nothing here is wired
into the pack's own merge gates. It exists so you can see the artifact
chain, including an audit finding that was **not** patched in code first.

Walk the files in order. Each step's only input is the previous step's
output.

## Step 1 — Intent (`intent-capture`)

Human wrote [`intents/2026-03-01-url-safe-titles.md`](intents/2026-03-01-url-safe-titles.md).

The implementing model did not edit it. The intent says *readers should be
able to share a stable, readable URL for a title* — not *add slugify.py*.

## Step 2 — Spec v1 (`spec-authoring`)

Isolated author turned the intent into
[`specs/title-slug.v1.md`](specs/title-slug.v1.md) (`status: frozen`, hash
set). Problem space only: inputs, outputs, invariants, Gherkin. No file
paths in the body. `covers:` is frontmatter for a hypothetical app.

## Step 3 — Plan v1 (`planning`)

[`plans/title-slug.v1.md`](plans/title-slug.v1.md) slices v1 into 2–5 minute
TDD tasks. It quotes scenario titles. It does not add Unicode or empty
input — those were not in the spec.

## Step 4 — Implementation (`implementation`)

Fresh subagent, worktree off a green baseline, TDD. See
[`implementation/note.md`](implementation/note.md) and
[`implementation/diff-summary.md`](implementation/diff-summary.md).

The builder shipped ASCII lowercase, spaces-to-hyphens, stripping of
characters outside `[a-z0-9-]`, and collapsed hyphens. They did **not**
define empty titles (the spec was silent).

## Step 5 — Audit v1 (`audit`)

Reviewer subagent received **only** spec v1 and the diff:
[`audits/title-slug.v1.2026-03-02T10.md`](audits/title-slug.v1.2026-03-02T10.md).

Finding: empty titles and non-ASCII letters are unspecified. The code maps
`""` to `""` and drops `"Été"` to `"t"`. Tests cannot tell you whether that
is what the human wanted. Verdict: **`return-to-spec`**. The auditor did
not tell the builder to "just treat empty as an error."

## Step 6 — Spec v2 (back to `spec-authoring`)

New file [`specs/title-slug.v2.md`](specs/title-slug.v2.md) with
`supersedes: specs/title-slug.v1.md`. v1 is **untouched**. v2 adds:

- empty / whitespace-only titles are rejected
- letters are processed after Unicode NFKD compatibility decomposition so
  `"Été"` becomes `"ete"`

## Step 7 — Plan v2, implement, audit pass

[`plans/title-slug.v2.md`](plans/title-slug.v2.md) covers only the new
scenarios (plus a regression task for v1 behavior that v2 still requires).

[`audits/title-slug.v2.2026-03-02T16.md`](audits/title-slug.v2.2026-03-02T16.md)
verdict: **pass**. Human sampled the judgment call on hyphen vs underscore
(underscores already forbidden by v1; no extra product debate).

## What a merge would require

On a real repo bootstrapped with this pack:

- tests green
- frozen spec covering implementation paths (here, v2)
- no modifications to committed files under `intents/`, `specs/`, `plans/`,
  `audits/` — v2 was an **add**
