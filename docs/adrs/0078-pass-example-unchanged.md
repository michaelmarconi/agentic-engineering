---
# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.
type: ADR
number: 0078
status: Accepted 👍
date: 2027-01-02
---

# Keep a recorded pass while its example is unchanged

## Question

When a spec changes, which of its examples' recorded passes does a verify run[^verify] still count?

## Decision

Chosen: a recorded pass counts for as long as the example's own text is unchanged, whatever happens
to the rule above it. What a run tries is the example: one starting point, one action and one
expected result. While that text is the same, checking it again repeats the same check.

## Background

Each requirement in a spec has a rule, the general statement, and one or more examples, the concrete
cases a verify run tries. [ADR 0068](0068-record-verify-verdicts.md) keeps a record of each example's
last verdict, so a later run can leave out those that passed. It ties each pass to the rule and the
example together. Rules are often extended to cover a new case, and the next run then proposes that
the person has every older example under that rule checked again. In one project, 17 passed examples
were proposed again this way with their own text unchanged, and two agents try each one. This ADR
replaces only that part of [ADR 0068](0068-record-verify-verdicts.md); the rest still applies.

## Options

| Option | Outcome | Why |
| --- | --- | --- |
| A pass depends on the example alone | Chosen | Repeats no check, and stores nothing new |
| A pass depends on the rule and the example, as now | Rejected | One edit to a rule resets every example under it |
| An agent compares the old and new rule, and judges whether each pass still counts | Rejected | The old rule must be found in git history, which is not reliable, and the agent can misjudge |

## Consequences

- Good: for passes recorded since this decision, a changed rule alone never causes another check.
- Good: the record keeps its layout, and there is nothing new to maintain.
- Bad: an example that a changed rule now contradicts keeps its pass until someone edits it. The spec's own review has to catch the contradiction.
- Bad: a sentence added to a rule without an example gives a run nothing new to check.
- Bad: a pass recorded before this decision stops counting if its rule has changed or changes later, so its example must be checked once more.

## Out of scope

- Whether the code changed since a pass: the person judges that, as [ADR 0068](0068-record-verify-verdicts.md) says, and can add any passed example back to a run.

## How we'll check

Applies to: any code that writes or reads the verify record.

1. Test: after only the rule changes, a pass recorded since this decision still counts, with its date and commit.
2. Test: after an example's own text changes, it is labelled "example changed since" and proposed again.
3. Test: a pass recorded before this decision still counts while its rule and example are both unchanged.
4. Test: an eval[^eval] adds a sentence and a new example to a passed requirement; the run proposes the new example and leaves out the old one.

## Open questions

None.

## Technical detail

**Fingerprint.** The record's `Fingerprint` column holds the first 8 hexadecimal characters of the
SHA-256 of the example's own text alone: the table holding its name, starting point, action and
expected result, with every run of whitespace collapsed to one space. The requirement's rule is no longer part of it.

**Reading.** The command that starts a verify run, `verify.py start`, labels an example with its recorded verdict when the row's
fingerprint matches, and "example changed since" when it does not. That label replaces "spec changed
since".

**Rows written before this decision.** Their fingerprint covers the rule and the example, so
the same command also accepts a row whose fingerprint matches that older calculation. Such a row gets the new
fingerprint when its example is next checked. Until then, a change to its rule still has the example
proposed again, once.

[^verify]: A verify run is the plugin's step that starts the product and checks it against its specs by using it as a person would, without reading its code: a first agent tries each example and gives a verdict, and a second agent tries to disprove it.
[^eval]: An eval is a test case in which a model runs the plugin on sample files and its output is graded.
