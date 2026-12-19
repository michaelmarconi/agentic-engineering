---
type: Domain
---

# Task app domain model

The concepts of a personal task app, what each means and how they relate.

## Lists

```mermaid
classDiagram
  direction TB
  class Task {
    title
    notes
  }
  class List
  class Inbox
  class Next
  class Done
  Task "*" --> "1" List : sits on
  List <|-- Inbox
  List <|-- Next
  List <|-- Done
```

### Task

One visible, physical action a person can do in one go.

- **Example:** "Call the dentist about Tuesday".
- **Not to be confused with:** a list, which is where a task sits.
- **Avoid:** todo, item.

### List

One of the three places a task can sit: inbox, next or done.

- **Example:** the inbox.
- **Not to be confused with:** a task, which sits on a list.
- **Avoid:** status, column.

### Inbox

The list where everything newly captured waits until it is sorted.

- **Example:** "Something about the boiler", jotted down and not yet thought through.
- **Not to be confused with:** next, whose tasks have been sorted.
- **Avoid:** unsorted.

### Next

The list of tasks that are sorted and ready to be done now.

- **Example:** "Buy stamps", with nothing standing in its way.
- **Not to be confused with:** the inbox, whose tasks are not sorted yet.
- **Avoid:** today, active.

### Done

The list of tasks that are finished.

- **Example:** "Call the dentist about Tuesday", once the call is made.
- **Not to be confused with:** next, whose tasks are still to do.
- **Avoid:** archive.

## Open questions

None.
