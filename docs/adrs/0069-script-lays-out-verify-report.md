---
# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.
type: ADR
number: 0069
status: Accepted 👍
date: 2026-12-15
supersedes: 0058
---

# Script lays out the verify report and keeps every line the agents wrote

## Question

What does the script that writes a verify run's[^verify] report do with a line in an agent's report
that is not one of the labelled lines the report is laid out from?

## Decision

Chosen: the verify script still lays out the report from the agents' labelled lines, and
keeps any other line an agent wrote as a note in the report instead of refusing the run. The agent
that gives the verdicts may also add one `Notes:` line for what applies to every example[^example].
A run whose verdicts can be read then always gives a report, and no line an agent wrote is dropped.

## Background

[ADR 0058](0058-script-lays-out-verify-report.md) had the script lay out the report from each
agent's labelled lines, and refuse a whole agent report holding any other line. In one run, the
first agent added a needed note on how it set up test data, with no labelled line
for it. The script refused it, so about 75 minutes of using the product gave no report and no record.

## Options

| Option | Outcome | Why |
| --- | --- | --- |
| Keep other lines as notes, and add a `Notes:` line | Chosen | A stray line no longer loses a run, and the agent knows where a note belongs |
| Only add a `Notes:` line | Rejected | The next stray line still loses a finished run |
| Only keep other lines as notes | Rejected | The agent is never told where a needed note belongs |
| Keep refusing the whole report | Rejected | One note line throws away a finished run |

## Consequences

- Good: a run whose verdicts can be read always ends with a report and a record.
- Good: every line an agent wrote reaches the report, under its example or as a note.
- Bad: a garbled verdict line becomes a note, so its example shows as not checked.
- Bad: a missing `Document:` line, an unknown verdict or a repeated example still stops the report.

## Out of scope

- How the report links to the spec, which [ADR 0059](0059-link-verify-report-github.md) decides.
- Where the report file goes and how it is shown, which [ADR 0051](0051-every-file-outside-scratchpad.md) decides.
- The record of verdicts, which [ADR 0068](0068-record-verify-verdicts.md) decides.
- The reports of the plugin's build and audit steps, which keep their layout.

## How we'll check

Applies to: the verify script's report step and the shape of the verify agents' reports.

1. Test: unit tests give the script sample agent reports and check the table, counts, details and commands it writes.
2. Test: unit tests check each agent's words reach the file unchanged, notes included.
3. Test: unit tests check a line outside the shape is kept as a note, naming the agent, and the report is written.
4. Test: unit tests check the script still refuses what puts a verdict at risk, saying where.
5. Demonstration: a test run of the verify command on a small made-up project reads the report it writes.

## Open questions

None.

## Technical detail

**Agent report shape.** `agents/verifier.md` and `agents/verify-checker.md` report:

```
Document: <path>
Started: <the start command, and whether the product started>    (verifier only)
Notes: <what applies to every example, such as how test data was set up>    (verifier only, optional)

<requirement number>. <requirement name>
- <example name>: <verdict>
  - Did: <what was run, as run>
  - Saw: <what came back, quoted exactly, cut to what decides it>
  - Why: <fail, not checked or rejected only>

Commands:
- <every command, in order, exactly as run>
```

The verifier's verdict is `pass`, `fail` or `not checked`; the checker's is `confirmed` or
`rejected`. An agent that checked nothing reports only its `Document:` line and an `Error:` line
with the reason. Indented lines straight after `Notes:` continue it.

**What the script writes.** `verify.py report` reads the reports the verify hook kept, and writes,
in order:

1. a title naming the spec and the requirements checked;
2. a header: the spec, the commit checked, the verifier's `Started:` line and its `Notes:` entry;
3. `## Result`: one bold line with the counts of passed, failed, disputed and not checked
   examples, and whether the checker agreed with every verdict; then one table with the columns
   `#` (right-aligned requirement number), `Requirement`, `Example` and `Result`, one row per
   example, the result one of ✅ Pass, ❌ Fail, ⚠️ Disputed or ⚠️ Not checked; then each spec's
   notes, among them the lines below;
4. `## What needs doing` and `## Caveats`, the agent's own sections, given on standard input;
5. `## Details`: per example a `### <n>. <example name> — <result>` heading, then `**Verifier**`
   and `**Checker** (confirmed or rejected)`, each with its `Did` and `Saw` bullets;
6. `## The repository after the run`, written by the script: whether the commit checked is still
   checked out, and every file that changed in the repository during the run;
7. `## Commands`: one collapsed `<details>` block per agent holding its command list.

**Lines outside the shape.** A line that fits no entry, such as a stray sentence, or an indented
line with no example or note above it, ends the entry before it. Under the spec's table, the script
writes that the named agent's report held lines outside its shape, kept as written, and quotes each one
in order.

**An example only one agent reported.** An example in one agent's report but not the other's,
such as one whose verdict line became a note, gets the result Not checked. Under the spec's table
the script names the example and the agent that left it out, and still writes the report.

**Refusals kept.** The script still refuses, with the agent and line, a report with no `Document:`
line, a verdict word it does not know, and an example given twice. Each would leave a verdict
wrong without a word.

A disputed result is a verdict the checker rejected. A spec whose verifier reported `Error:` gives
each requested requirement one row, not checked.

[^verify]: A verify run is the plugin's step that starts the product and uses it from outside, as a person would, to check it against its specs, with one agent giving each example a verdict and a second agent trying to disprove it.
[^example]: In a spec, a requirement is one numbered rule the product must follow, and an example is one case under it, with a starting state, an action and the expected result, that can be tried on the product.
