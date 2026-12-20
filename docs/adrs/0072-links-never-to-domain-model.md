---
# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.
type: ADR
number: 0072
status: Draft 📝
date: 2026-12-20
supersedes: 0054
---

# Allow links from lifecycle documents only to each other and the web, never to the domain model

## Question

Which links into the repository may the lifecycle's documents[^lifecycle] hold, now that the domain
model is one of them?

## Decision

Chosen: the hook[^hook] refuses any new link from a lifecycle document into the repository unless it
leads to another lifecycle document other than the domain model: no document may link to the domain
model. Anything else
in the repository, code included, can still be renamed, moved or deleted without the document being
edited, so the rule [ADR 0054](0054-lifecycle-links-only-web.md) set for every other
target is carried over unchanged.

## Background

ADR 0054 lets a lifecycle document link to any other lifecycle document, and leaves which may refer
to which to the agents that review each document. The domain model, added as a sixth kind of
document, differs from the other five in one way that matters here: it is edited in place, often,
by renaming and redefining the concepts specs rely on. A link to one of its concepts from an
accepted spec would keep pointing there while the concept beneath it changed, so the spec would
quietly come to say something its reader never accepted. Each spec therefore states in its own
words the concepts it relies on, and the skills compare the two instead: `/domain` after a change to
the model, `/spec` as a spec is written and `/audit` at any time.

## Options

| Option | Outcome | Why |
| --- | --- | --- |
| Allow links to the domain model, as to any lifecycle document | Rejected | A link stays while the concept it leads to is renamed or redefined, so an accepted spec changes meaning without being edited |
| Leave links to the domain model to the reviewers alone | Rejected | A reviewer sees a link only when its document is next reviewed; an accepted spec is not reviewed again |
| Refuse every link to the domain model in the hook | Chosen | The rule holds on every edit, whoever makes it, and the checks that compare specs with the model do the work a link would have done |

## Consequences

- Good: an accepted spec says what it said when it was accepted, whatever later happens to the
  domain model.
- Good: a change to the domain model edits no other document, so the person settles each
  disagreement it causes, one at a time.
- Bad: a spec repeats in its own words what the domain model already says, and the two can drift
  apart; `/domain`, `/spec` and `/audit` report where they have.
- Bad: an edit adding such a link is refused and has to be made again.

## Out of scope

- Everything else ADR 0054 left out of scope, which stays so: a file path written as plain text, a
  link a document already held before the edit, a link to a heading of the same document, a web
  link starting `//`, and edits not made with the agent's file-editing tools.
- Which of the other lifecycle documents may refer to which, still left to the agents that review
  each document. The domain model refers to none, as the brief refers to none; its reviewer checks
  that, as the brief's does.
- How the skills compare specs with the domain model, which their own pages describe.

## How we'll check

Applies to: any edit an agent makes to one of the six kinds of lifecycle document.

1. Test: unit tests give the hook edits that add a link to the domain model from the brief, a spec
   and an ADR, and check that each is refused, while the domain model's own links are checked as
   0054 says.
2. Test: the audit script's unit tests check that a link to the domain model already in a spec or a
   plan, and one from the domain model to a spec, are each reported as a problem.
3. Test: a sample conversation asks for a spec linking to the domain model, and the spec written
   states the concepts in its own words instead and the reply says why.

## Open questions

None.

## Technical detail

**The hook.** `scripts/reference_check.py` runs just before each Write, Edit or MultiEdit, as ADR
0054 set out, and reads the same kinds of link. It checks `docs/domain.md` as it checks the other five
kinds, and on top of 0054's refusals, an edit is refused if it adds a link that leads to
`docs/domain.md` from any other document. The refusal for a link to the domain model says that no document
refers to it, and asks the agent to state the concepts the document relies on in its own words.

**The audit.** `skills/audit/scripts/audit.py` reports, under references, every link to the domain
model a document already holds, and every link from it to another lifecycle document, since the hook
sees only new edits.

[^lifecycle]: The lifecycle's documents are the six kinds its skills write: the brief (what the product is and who it is for), the domain model (the concepts the product works with and how they relate), specs (what one capability should do), ADRs, plans (one piece of work to build) and spike records (the write-up of a throwaway experiment that tests one idea).
[^hook]: A hook is a script the coding tool runs automatically at set moments, here just before the agent edits a file.
