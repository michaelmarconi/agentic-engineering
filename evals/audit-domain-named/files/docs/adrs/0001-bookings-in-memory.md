---
type: ADR
number: 0001
status: Accepted 👍
date: 2026-09-01
---

# Keep bookings in memory

## Question

Where does the app keep bookings?

## Decision

Chosen: in memory, because the shop restarts the app only when it closes.

## Background

One mechanic, one computer.

## Options

| Option | Outcome | Why |
| --- | --- | --- |
| A database | Rejected | Nothing to install is wanted |
| In memory | Chosen | Simplest |

## Consequences

- Good: nothing to install.
- Bad: bookings are lost on a restart.

## Out of scope

- Backups.

## How we'll check

Applies to: `src/bookings.py`.

1. Inspection: bookings live in a dictionary.

## Open questions

None.

## Technical detail

None.
