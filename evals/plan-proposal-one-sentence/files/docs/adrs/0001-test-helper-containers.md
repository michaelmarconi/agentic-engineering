---
# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.
type: ADR
number: 0001
status: Accepted 👍
date: 2026-11-02
---

# Run the tests' helper services in containers

## Question

How do the tests get the database and the mail server they need?

## Decision

Chosen: the tests start the database and the mail server in containers, because every developer
then tests against the same versions.

## Background

The tests need a database and a mail server, and developers' own machines had different versions.

## Options

| Option | Outcome | Why |
| --- | --- | --- |
| Containers started by the tests | Chosen | Same versions everywhere |
| Each developer installs them | Rejected | Versions drift between machines |

## Consequences

- Good: every run uses the same versions.
- Bad: the first run downloads the images.

## Out of scope

- The model server, which the test helpers start themselves.

## How we'll check

Applies to: the tests' helper services.

1. Inspection: the test helpers start both services in containers.

## Open questions

None.

## Technical detail

None.
