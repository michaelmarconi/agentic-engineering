---
# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.
type: ADR
number: 0002
status: Accepted 👍
date: 2026-11-20
---

# Start one model server per test run

## Question

Should each test file start its own model server, or should one serve the whole test run?

## Decision

Chosen: one model server serves the whole test run, because loading the model takes about 20
seconds and each test file now pays it again.

## Background

The test helpers start a fresh model server for every test file, so the suite spends most of its
time loading the same model. [ADR 0001](0001-test-helper-containers.md) left the model server out.

## Options

| Option | Outcome | Why |
| --- | --- | --- |
| One server for the whole run | Chosen | The model loads once |
| One server per test file | Rejected | The model loads once per file |

## Consequences

- Good: the suite no longer reloads the model for every file.
- Bad: tests share one server, so one test's leftovers can reach another.

## Out of scope

- How the server is started, kept healthy and cleaned up between files: left to the plan.

## How we'll check

Applies to: the test helpers.

1. Inspection: the test helpers start the model server once per run.

## Open questions

None.

## Technical detail

None.
