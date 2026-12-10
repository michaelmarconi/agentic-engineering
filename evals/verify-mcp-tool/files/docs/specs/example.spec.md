---
# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.
type: Spec
status: Accepted 👍
date: 2026-11-10
---

# Item count

## Story

When a person keeps a list of items, they want to ask how many there are, so they know without
counting by hand.

## In scope

- Counting the items in the list.

## Out of scope

- Adding or removing items.

## Requirements

### 1. Tell the number of items

When the person asks for the number of items, the product SHALL tell them how many items the list
holds.

| Example | Three items |
|---|---|
| Given | a list holding three items |
| When | the person asks for the number of items |
| Then | they are told 3 |

#### How we'll check

Demonstration.

## Open questions

None.
