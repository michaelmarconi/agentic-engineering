---
# Change status only through the sdlc plugin's skills, which check each change; a change made by hand is not checked.
type: Spec
status: Accepted 👍
date: 2026-09-01
---

# Long repair bookings

## Story

When a repair needs more than one slot, a customer wants to book it in one go, so they don't have to make several bookings.

## In scope

- What the requirements below say.

## Out of scope

- Anything else.

## Requirements

### 1. Booking several slots

When a customer books a repair that needs more than one slot, the system SHALL let one booking take up to three slots in a row on the same day.

| Example | Booking several slots |
|---|---|
| Given | Saturday has free slots at 10am, 11am and 12pm |
| When | a customer books a wheel rebuild into all three |
| Then | one booking holds the 10am, 11am and 12pm slots |

#### How we'll check

An automated test.

## Constraints

- None.

## Open questions

None.
