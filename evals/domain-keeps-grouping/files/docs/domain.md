---
type: Domain
---

# Task app

The concepts of a personal task app, what each means and how they relate.

## Overview

```mermaid
classDiagram
  class Task
  class List
  class Project
  Task "*" --> "1" List : sits on
  Task "*" --> "0..1" Project : part of
```

A task sits on one list and may be part of a project.

## Lists

```mermaid
classDiagram
  class Task {
    title
    notes
  }
  class List
  Task "*" --> "1" List : sits on
```

### Task

One visible, physical action a person can do in one go.

- **Example:** "Call the dentist about Tuesday".
- **Not to be confused with:** a project, which takes more than one task.
- **Avoid:** todo, item.

### List

One of the places a task can sit: inbox, next or done.

- **Example:** the inbox.
- **Not to be confused with:** a project, which a task is part of rather than sits on.
- **Avoid:** status, column.

## Projects

```mermaid
classDiagram
  class Project {
    outcome
  }
  class Task
  Task "*" --> "0..1" Project : part of
```

### Project

An outcome the person wants that takes more than one task to reach.

- **Example:** "Moved into the new flat".
- **Not to be confused with:** a task, which is done in one go.
- **Avoid:** goal, epic.

## Open questions

None.
