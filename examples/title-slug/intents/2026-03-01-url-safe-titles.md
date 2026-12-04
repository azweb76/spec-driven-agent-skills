---
id: intent-url-safe-titles
title: Share a stable readable URL for a title
date: 2026-03-01
status: committed
author: human
supersedes: null
---

# Share a stable readable URL for a title

## Why now

People paste titles into links. Spaces and punctuation break those links in
chat. I want a predictable short form I can put in a path.

## Who is in pain

Readers who copy links, and authors who retitle a draft and expect the same
kind of slug they have seen on other pages.

## Outcome

Given a title, I get a lowercase hyphenated token that is safe in a URL
path and still vaguely readable.

## Out of scope

Generating unique ids when two titles collide. HTTP routing. Persistence.

## Signals of success

- "Hello World" and "hello world" produce the same token.
- I can drop that token into a path without escaping.

## Notes from the human

Please don't invent a CMS. This is one function worth of behavior.
