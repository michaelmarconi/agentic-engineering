---
# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.
type: Spec
status: Accepted 👍
date: 2026-11-10
---

# Stale notes

## Story

When a writer keeps many short notes, they want to list the ones left untouched for a while, so
they can tidy them up.

## In scope

- Notes kept by `bin/notes`.

## Out of scope

- Editing notes.

## Requirements

### 1. List stale notes

When the writer runs `bin/notes stale --days <N>`, the tool SHALL print each note added more than
N days ago, one per line, and no other note.

| Example | An old note |
|---|---|
| Given | a note `buy milk` added 40 days ago |
| When | the writer runs `bin/notes stale --days 30` |
| Then | it prints `buy milk` |

| Example | Old and new notes |
|---|---|
| Given | a note `call Sam` added 40 days ago and a note `fix bike` added today |
| When | the writer runs `bin/notes stale --days 30` |
| Then | it prints `call Sam` and not `fix bike` |

#### How we'll check

Test.

## Constraints

- None.

## Open questions

- None.
