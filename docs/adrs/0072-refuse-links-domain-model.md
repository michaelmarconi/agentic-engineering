---
# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.
type: ADR
number: 0072
status: Draft 📝
date: 2026-12-20
supersedes: 0054
---

# Refuse links between the domain model and other lifecycle documents

## Question

Which links into the repository may the lifecycle's documents[^lifecycle] hold, now that the domain
model is one of them?

## Decision

Chosen: refuse every link between the domain model and the other lifecycle documents in the
hook[^hook], and report old ones in the plugin's `/audit` command, which checks every document when
asked. The hook refuses any new link from a lifecycle document into the repository unless it leads to another
lifecycle document, and also refuses any new link to the domain model from another document, or
from the domain model to another document, and the audit reports any such link a document already
holds. The domain model is edited in place,
often, so a link to one of its concepts from an accepted spec would change what the spec means with
no edit to the spec to show it, and a link from it to a spec would make the domain model's meaning
depend on a spec that can change. The rest of the rule that [ADR 0054](0054-lifecycle-links-only-web.md) set is
carried over unchanged, since anything else in the repository, code included, can be renamed,
moved or deleted without the document being edited.

## Background

[ADR 0054](0054-lifecycle-links-only-web.md) lets a lifecycle document link to any other lifecycle
document. The domain model has now been added as a sixth kind of lifecycle document, and unlike the
other five it is changed by renaming and redefining the concepts that specs rely on.

## Options

| Option | Outcome | Why |
| --- | --- | --- |
| Allow links to and from the domain model, as for any lifecycle document | Rejected | A link stays while the concept it leads to is renamed or redefined, so an accepted spec changes meaning without being edited |
| Leave links to and from the domain model to the reviewers alone | Rejected | A reviewer sees a link only when its document is next reviewed; an accepted spec is not reviewed again |
| Refuse every link between the domain model and other lifecycle documents in the hook, and report old ones in the audit | Chosen | The rule holds on every edit, whoever makes it, a link made before it is still found, and the checks that compare specs with the model do the work a link would have done |

## Consequences

- Good: an accepted spec says what it said when it was accepted, whatever later happens to the
  domain model.
- Good: every link between the domain model and another lifecycle document that the audit reports
  is one the hook would refuse, so the two never disagree about such a link.
- Bad: a spec repeats in its own words what the domain model already says, and the two can drift
  apart; the plugin's commands that compare specs with the domain model report where they have.
- Bad: an edit adding such a link is refused and has to be made again.

## Out of scope

- Everything else [ADR 0054](0054-lifecycle-links-only-web.md) left out of scope, which stays so: a
  file path written as plain text, a link to a heading of the same document, a web link starting
  `//`, and edits not made with the agent's file-editing tools. A link a document already held
  before an edit is still not refused by the hook, but the audit reports it when it is to or from
  the domain model.
- Which of the other lifecycle documents may refer to which, still left to the agents that review
  each document.
- Removing a link the audit reports: the audit only suggests it, and whoever next edits the
  document removes the link, as that document's status allows, so a decided ADR keeps its link.
- How the plugin's commands compare specs with the domain model, which their own pages describe.

## How we'll check

Applies to: every link a lifecycle document holds, whether an edit adds it or the document already
held it.

1. Test: unit tests give the hook edits that add a link to the domain model from the brief, a spec
   and an ADR, and from the domain model to a spec, and check that each is refused, while a link
   from an ADR to another ADR still passes.
2. Test: the audit script's unit tests check that a link to the domain model a spec or a plan
   already holds, and one from the domain model to a spec, are each reported as a problem.
3. Test: a sample conversation asks for a spec linking to the domain model, and the spec written
   states the concepts in its own words instead and the reply says why.

## Open questions

None.

## Technical detail

**The hook.** `scripts/reference_check.py` runs just before each Write, Edit or MultiEdit, as
[ADR 0054](0054-lifecycle-links-only-web.md) set out, and reads the same kinds of link. It checks
the domain model as it checks the other five kinds, and on top of those refusals it refuses an edit
that adds a link to the domain model from any other document, or from the domain model to any other
lifecycle document. Each refusal says why and asks the agent to state what matters in the
document's own words.

**The audit.** `skills/audit/scripts/audit.py` reads every lifecycle document's links as they stand
and lists, among the problems with the documents, each link to or from the domain model.

[^lifecycle]: The lifecycle is the plugin's step-by-step way of building software, and its documents are the six kinds the plugin's commands write: the brief (what the product is and who it is for), the domain model (the concepts the product works with and how they relate), specs (what one capability should do), ADRs (architecture decision records, each recording one decision about how the product is built, like this one), plans (one piece of work to build) and spike records (the write-up of a throwaway experiment that tests one idea).
[^hook]: A hook is a script the coding tool runs automatically at set moments, here just before the agent edits a file.
