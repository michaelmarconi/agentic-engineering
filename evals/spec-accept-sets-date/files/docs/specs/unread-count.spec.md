---
type: Spec
status: Draft 📝
date: 2026-10-01
---

# Unopened count

## Story

When forty or so notifications a day come in, Lena wants to see how many have not been
opened yet without opening the list, so they can tell whether any are still unopened,
including ones that came in overnight. The product already records which notifications each person
has opened, so ones from before this change are counted the same way.

## In scope

- The number of unopened notifications shown on the bell icon
- Opening one notification by clicking it in the notification list

## Out of scope

- Marking all notifications as opened at once
- Sending notifications by email
- Changing the number on a page that is already open: it changes at the next page load

## Requirements

### 1. Show the unopened count

WHEN a page loads for a person with at least one notification they have not opened, the system
SHALL show the exact number of them on the bell icon.

| Example | Some unopened |
|---|---|
| Given | Lena has 40 notifications, 3 of them unopened |
| When | Lena loads any page |
| Then | the bell icon shows 3 |

| Example | One unopened |
|---|---|
| Given | Lena has 40 notifications, 1 of them unopened |
| When | Lena loads any page |
| Then | the bell icon shows 1 |

| Example | More than two digits |
|---|---|
| Given | Lena has 120 unopened notifications |
| When | Lena loads any page |
| Then | the bell icon shows 120 |

#### How we'll check

Test that loads a page with 120 unopened notifications, then with 3 and then with 1, and checks
the bell shows each number.

### 2. Hide the count at zero

WHEN a page loads for a person with no notification they have not opened, the system SHALL show
the bell icon with no number.

| Example | None unopened |
|---|---|
| Given | Lena has opened all 40 of Lena's notifications |
| When | Lena loads any page |
| Then | the bell icon shows no number |

#### How we'll check

Test that opens all 40 notifications, loads a page and checks the bell shows no number.

### 3. Opening a notification

WHEN a person clicks a notification in the list, the system SHALL count it as opened on every
page loaded after that.

| Example | First open |
|---|---|
| Given | Lena has 3 unopened notifications |
| When | Lena clicks one of them in the list and then loads any page |
| Then | the bell icon shows 2 |

| Example | Opening one already opened |
|---|---|
| Given | Lena has 2 unopened notifications |
| When | Lena clicks a notification opened yesterday and then loads any page |
| Then | the bell icon still shows 2 |

#### How we'll check

Test that starts with 3 unopened notifications, clicks one and checks the bell
shows 2 after a reload, then clicks an already opened one and checks it still shows 2.

## Constraints

- None.

## Open questions

- None.
