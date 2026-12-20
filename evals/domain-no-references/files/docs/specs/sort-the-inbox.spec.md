---
type: Spec
status: Accepted 👍
date: 2026-09-01
---

# Sort the inbox

## Story

When a task has been captured, the person wants to sort it out of the inbox, so their inbox holds only what they have not thought about yet.

## In scope

- Moving one task from the inbox to another list.

## Out of scope

- Sorting several tasks at once.

## Requirements

### 1. Moving a task to next

When the person marks a task in the inbox as ready to do, the system SHALL show it on the next list and no longer in the inbox.

| Example | Moving a task to next |
|---|---|
| Given | the inbox holds `Buy stamps` |
| When | the person marks `Buy stamps` as ready to do |
| Then | `Buy stamps` is on the next list and not in the inbox |

#### How we'll check

An automated test.

## Constraints

- None.

## Open questions

None.
