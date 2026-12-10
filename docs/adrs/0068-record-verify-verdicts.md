---
# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.
type: ADR
number: 0068
status: Accepted 👍
date: 2026-12-10
---

# Keep a dated record of verify verdicts in the repository, one file per spec

## Question

Where does a verify run[^verify] keep its verdicts, so a later run can tell which examples were
already checked?

## Decision

Chosen: the verify script writes one file per spec under `docs/verification/`, with one row per
example giving its last verdict, the commit and the date, and never the evidence. The person
commits it, as with the documents the other skills write. A verify run can be slow and costly, so a
record that saves repeating a check saves more than it costs.

## Background

[ADR 0051](0051-every-file-outside-scratchpad.md) keeps each run's report in the session's
scratchpad[^scratchpad], which is cleared when the session ends. Some projects verify one spec
over several runs. No later run can then tell which examples passed, so the person
repeats costly checks or works out by hand what is left. This ADR replaces only one sentence of
[ADR 0040](0040-verify-built-product-outside.md), which created verify: that it "changes no file in
the repository".

## Options

| Option | Outcome | Why |
| --- | --- | --- |
| No record; people keep reports by hand | Rejected | The cost that prompted the change stays |
| One record file per spec, verdicts only | Chosen | Each spec's results change on their own |
| A record in the plugin's data folder[^data] | Rejected | Kept per computer and deleted on uninstall, so other computers, people and cloud sessions never see it |
| One record file for every spec | Rejected | Every run rewrites a file shared by unrelated specs |
| Verdicts stored in the spec itself | Rejected | An accepted spec would change at every run |
| Verify commits the record itself | Rejected | Verify has no commit step of its own, and could commit to the default branch |

## Consequences

- Good: a run proposes only examples not yet passed, or whose requirement changed since.
- Good: the record holds no evidence, so no private data from the product reaches the repository.
- Good: a full run can rebuild a deleted record.
- Bad: verify now writes a new kind of file into the person's repository.
- Bad: until the record is committed, the next run refuses to start.
- Bad: a reader may take an old pass as current, so the file says it is history.

## Out of scope

- Whether the code changed since a pass: the person judges from the commit and date; the audit[^audit] checks code against its spec and writes nothing to the record.
- Where the run's report goes, which [ADR 0051](0051-every-file-outside-scratchpad.md) decides.
- The report's layout, which [ADR 0058](0058-script-lays-out-verify-report.md) decides.

## How we'll check

Applies to: any code that writes or reads the verify record.

1. Test: after a sample run, the record holds one row per checked example and no evidence text.
2. Test: a row whose requirement text changed is labelled "spec changed since" and proposed again.
3. Test: rows of examples the run did not check are left as they were.
4. Test: an eval whose record shows two of a spec's three requirements passed proposes checking only the third.
5. Inspection: no step of verify commits the record.

## Open questions

None.

## Technical detail

**Place and name.** `docs/verification/<spec name>.verified.md` for `docs/specs/<spec name>.spec.md`.
`verify.py report` writes it, from the agents' reports, which follow a fixed format, never from Claude's text.

**Layout.** One line at the top: "A history of verify runs, not the product's current state.
Written by /agentic:verify; do not edit by hand." Then one table:

| Requirement | Example | Last checked | Verdict | Commit | Fingerprint |
| --- | --- | --- | --- | --- | --- |

`Verdict` is pass, fail, disputed or not checked: disputed means the second agent rejected the
first agent's verdict, and not checked means the run tried the example but could not judge it.
`Last checked` is the run's date, YYYY-MM-DD. `Commit` is the 7-character id of the commit that
`verify.py start` prints when a run begins.

**Fingerprint.** The first 8 hexadecimal characters of the SHA-256 of the requirement's rule
followed by that example's text, with every run of whitespace collapsed to one space. It needs no
git history, so it still works after a squash merge removes the checked commit.

**Updating.** A run replaces the rows of the examples it checked and keeps every other row.
Rows of requirements no longer in the spec are dropped.

**Reading.** `verify.py start` reads each named spec's record and labels each example: passed,
failed, disputed, not checked, never checked, when it has no row, or spec changed since, when the
fingerprint no longer matches. The skill proposes every example except passes whose fingerprint matches, and
shows each pass with its date and commit.

**Committing.** Verify writes the file and commits nothing. Its closing reply names the file for
the person to commit. `start` keeps refusing while anything is uncommitted, the record included.

[^verify]: A verify run is the plugin's step that starts the product and checks it against its accepted specs from outside: a first agent tries each example and gives a verdict, and a second agent tries to disprove it. Neither reads the code.
[^scratchpad]: The scratchpad is a temporary folder Claude Code gives each session.
[^data]: The plugin's data folder is a folder Claude Code gives each plugin in the person's home folder, kept on that computer until the plugin is uninstalled.
[^audit]: An audit is the plugin's step that reads the code beside each accepted spec and ADR and reports where they disagree.
