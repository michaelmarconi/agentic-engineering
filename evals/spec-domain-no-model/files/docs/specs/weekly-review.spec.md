---
type: Spec
status: Accepted 👍
date: 2026-09-01
---

# Weekly review

## Story

When the week ends, the person wants to see how many tasks they finished, so they can tell whether the week went well.

## In scope

- A count of the week's finished tasks.

## Out of scope

- Charts of past weeks.

## Requirements

### 1. Finished this week

When the person opens the weekly review, the system SHALL show how many tasks moved to done in the last seven days.

| Example | Finished this week |
|---|---|
| Given | 4 tasks moved to done since last Friday |
| When | the person opens the weekly review on Friday |
| Then | it shows `4 finished this week` |

#### How we'll check

An automated test.

## Constraints

- None.

## Open questions

None.
