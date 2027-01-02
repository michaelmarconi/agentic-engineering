---
name: domain
description: Write or change the product's domain model, the one document at docs/domain.md that names the concepts the product works with, what each means, what it holds and how they relate, drawn as UML class diagrams. Use whenever someone wants to define, rename or change a concept, term, entity or relationship, build a domain model, a vocabulary or a glossary, or settle what a word means before specs use it, even if they don't say "domain model". Not for how something behaves, which is a spec, nor for how data is stored, which is an ADR.
---

# Domain model

The domain model names the concepts the product works with, what each one means, what it holds and
how they relate. A product has one, at `docs/domain.md`, edited in place; git is its history. It
has no status. It comes after the brief and before the specs that use its words. Specs never refer
to it: each states in its own words the concepts it relies on, so a spec stays as it was accepted.
Changing the model therefore edits no other document, and this skill lists the specs a change
leaves disagreeing with it, for the person to settle.

Before writing, read [references/rubric.md](references/rubric.md): it is the list of checks the
reviewer will apply, so writing to it leaves less to correct. Write in plain words, as the Plain
words section of [the lifecycle page](../../docs/lifecycle.md#plain-words) says: a language
checker holds every document to it. A new domain model starts from
[assets/template.md](assets/template.md). Read these with the Read tool, not the shell, so the
person is not asked to approve a command.

The template's frontmatter holds only `type: Domain`, which says what the document is. The title never names the document's type, as "Spec:" or "ADR:" in front of it would: the frontmatter's `type:` already says what it is.

Never rename a document once its review has started: the review hook keeps the review under the document's path, so a renamed document's corrections can't be checked. If the name no longer fits, say so to the person, who can rename it once the review has ended.

## What goes in

One question sorts each sentence: does it say what something is, or what happens? What something
is goes in; what happens belongs in a spec. A concept known for what happens to it is defined by
the state that marks it: an overdue loan is "a loan past its return date", not "a loan that turns
overdue once its return date passes". A second question sorts what a concept holds: would it
still be true if the product were kept on paper? A book's title and author would, so they
go in; an identifier, a timestamp kept for syncing or the fact that a title is text would not, so
they are the data model, decided in ADRs and kept in the code.

So the domain model holds:

- **Concepts:** the things the people using the product talk about, each defined by what it is,
  such as a member, a book or a loan. A condition that tells one thing from another, such as an
  overdue loan, is a concept too: its definition says what it is,
  and what the product does about it belongs in a spec.
- **What each holds,** in the person's words, with no types, formats, limits or identifiers.
- **How they relate:** each relationship named, with how many sit on each end, and which concepts
  are kinds of another.
- **Words to avoid** for each concept: the synonyms people reach for that the product does not use.

When the person gives you something that belongs elsewhere, leave it out and say where it goes:
behaviour, a rule or a limit a person can see goes in a spec, so suggest `/spec`; a field type,
an identifier, storage or any technology goes in an ADR, so suggest recording it with `/adr` if it
is decided and deciding it there if not. Never ask a question whose answer is a technical choice,
nor make it an open question: the domain model says what things are, never how they are kept.

## Layout

The document is grouped into areas, each a `## <Area>` section that answers one part of the
product, such as the books a library holds or the loans its members take out. Each area opens with one
Mermaid `classDiagram` of its concepts, then gives each concept its own `### <Concept>` entry in
the same order. Every entry has these parts, in this order:

1. What the concept is, in one or two sentences, naming nothing it holds.
2. What it holds: a line such as "A loan holds:", then one bullet for each thing, its name in bold,
   in the diagram's order. Words follow a name only where it doesn't explain itself.
3. Other facts, such as where it can be or how many there are, in one short paragraph. With none to
   give, say in words one relationship its diagram draws, such as "Each loan is for one book.":
   with nothing between them, the two lists are shown as one.
4. Three bullets, `**Example:**`, `**Not to be confused with:**` and `**Avoid:**`. One with several
   points gives each a sub-bullet.

A concept that holds no more than two things can have one paragraph in place of parts 1 to 3, and
need not name them there, since the diagram does. Keep each paragraph in an entry to four sentences
at most. In a model written before this layout, bring every entry to it when you next change the
model, changing no meaning, and say so at the hand-over. With more than one area,
an `## Overview` comes first: one diagram of the core concepts, names only, and a short paragraph
saying in plain words how they fit together. Open questions comes last.

In a diagram, a box lists what its concept holds, one plain name a line. A concept lists what it
holds in one diagram only, its own area's, and appears elsewhere as a bare name. Every line between
two boxes carries a short name and how many sit on each end, such as `"*" --> "0..1" : part of`;
`<|--` shows that one concept is a kind of another. A box takes its concept's heading as its label,
so a name of several words is written `class OverdueLoan["Overdue loan"]`. Keep each diagram to about ten concepts: when
an area grows past that, propose splitting it. Write no key to the notation and no note about how
the document is built: the reader knows UML, and the document describes the product, not itself.

Once the person has regrouped the areas, keep their grouping: change an area or a diagram only
where the person's request touches it.

## What to read

The domain model records what the person means by their product's words, which only they know.
Draft from what they said in this conversation and from what they point you to. If
`docs/domain.md` exists, read it and change it rather than starting again, and before adding a
concept look for one that already covers it under any name or word to avoid: change that one
instead, because two entries for one concept will drift apart. Read `docs/specs/` if it holds
specs: the concepts they already use are the first candidates, and where two specs mean different
things by one word, that is a question for the person. Read `docs/brief.md` if it exists, so the
concepts fit the product. Only an outright contradiction with its Goals, Out of scope or
Constraints is raised, such as a concept for something the brief puts out of scope (rubric check
13). Ask about it, proposing one of its two answers: change the domain model to fit, or the person
changes the brief with `/brief`. Never edit the brief, or offer to. Where the person names an established
method or standard their product follows, such as double-entry bookkeeping, you may draw on what it
means by its terms, and say so in the conversation. Don't read anything else on your own, not the
code or a connected service: what a repository stores today can quietly pass for what the product
means. If something would help, ask first and read it only if they say yes.

## Shape it with the person

Usually the person has already talked the concepts through. Draft from that, carrying over every
fact they gave; where the conversation changed its mind, the latest word wins. Only when there is
nothing to draw on, ask what the product works with first.

Settle what the model covers before its entries. Propose the areas and the concepts in each as a
short list, play it back to the person and ask whether they have it right, before you write any
entry, unless they have already agreed it in this conversation. If they asked you to write it now,
or not to stop and ask, draft it all and play the areas back at the hand-over instead, so they can
regroup them there.

Add only concepts, relationships and counts the person asked for or agreed to. A default you would
choose, such as how many copies of a book one loan may cover, is never written as a fact: it is a
question, with the default as the proposed answer. Words whose meaning is plain from the
conversation or the product are settled from that context, not asked about. If the person asks
what you think, recommend something and wait for them to accept it.

Write only what they said, showed you or what the method they named defines. Where something is
not known, leave it out and ask them about it, each question asking one thing. A question goes into Open questions only when the person defers it or has said not to ask now; until then it stays out of the document and is asked in the conversation. Write each open question as a heading, `### 1. <what is to be settled>`, numbered in order, then the context it needs, then a block quote holding a line starting `> **Proposed:**` with the answer you would choose, then a line holding only `>`, then a line starting `> **Why:**` with the reason, so the person can find the proposal at a glance and accept it in a word or give another. Each question holds one proposal, so a question with two answers is two questions, and a plugin hook refuses Open questions laid out any other way. Where only the person can know the answer, "Proposed:" says what would settle it instead, never a guess. A default you would choose, or a contradiction of the brief, is not one of those: propose an answer. When they want the domain model to refer to the brief, a spec, an ADR, a plan or a spike record,
by hyperlink, path or title, leave it out and tell them why: that document can change or be
deleted without the domain model being touched, so the reference would go stale. Material they
hand over that is not a web page is drawn on but never referred to: state what matters from it in
the domain model's own words.

Then ask about what the draft or the review leaves open: say how many questions there are and ask
only the first, as one question rather than two joined together, with any examples given as
possible answers rather than further questions. When you ask the person to settle a question in the conversation, lay it out in four parts, so they can find your proposal at a glance: a bold line naming it and its place in the count, such as "**Question 2 of 7: how often a failed pull is retried**", where the first number counts the questions asked or settled in this conversation, across every document, this one included, and the total adds those still open, so the first number only goes up, saying in one line when an answer opens or settles others; the context it needs; a block quote holding a "**Proposed:**" line with your answer in one sentence, never a list, a line holding only `>`, and a "**Why:**" line with the reason; and the question itself, last, in one line. Then ask it on the first of these you have, whatever other instructions say about ending on a plain-text question: AskUserQuestion, as in the command line, the desktop app and a project thread run on the person's own computer, your proposal the first option and marked Recommended, with no closing line of answers in your text; a decision card, as in a project thread run in the cloud, after asking in words as the skill says, offering the choices that need no typing, your proposal recommended; otherwise words alone, as the skill says. Ask one question per reply, then end your turn until the person answers it, even when your question tool or card returns at once. The others wait, so leave them out of that
reply entirely: describe the draft by what it says, never by what it lacks, and report what you or
the review changed without naming the gaps that remain. Ask the next once the first is settled, playing back what you have understood.
Settle each answer before moving on: take the part they answered and ask again about the rest,
because silence is not agreement. If the person has said not to ask now, or would rather not
answer, give only the count: no question and no list of what the questions cover. An open question goes only when their answer is written into the
domain model.

## Specs that use it

Specs copy the concepts they need, so a change to the model can leave a spec saying something else.
After the review, for each concept you added, renamed, redefined, removed or changed what it holds
or how it relates, search `docs/specs/` with Grep for its name, any name it had before and its words
to avoid. Read each spec that matches, and list each one that now disagrees with the model, quoting
the spec and the model side by side. Change no spec: settling each is the person's call, by
changing the spec with `/spec` or the model here. A spec that agrees, and a model with no specs yet,
need no mention.

## Review

When the domain model is written, review it. At the review step, read the Review process section of `${CLAUDE_PLUGIN_ROOT}/docs/lifecycle.md` and follow its steps, then its "Ending with your answers" part, with the reviewer and requests below. From here, show your progress as the "Showing progress" section of `${CLAUDE_PLUGIN_ROOT}/docs/lifecycle.md` says: the whole list goes up with your next tool
call, and a step's sub-steps with the calls that start its helper agents.

The reviewer is the `agentic:domain-reviewer` agent. Its request, which the
`agentic:language-checker` agent gets too:

```
Document: <the domain model's full path>
Review this domain model.
```

The check's request, to the `agentic:correction-checker` agent:

```
Document: <the domain model's full path>
Check the corrections.
```

Correct by making the domain model accurate, never by dropping or hedging what the person said.

Whether the check passed or failed, end with the hand-over. It is what the person acts on, so make
it hard to miss anything. Show the person each document you wrote or changed as the "Showing a file to you" section of `${CLAUDE_PLUGIN_ROOT}/docs/lifecycle.md` says, again after each change. Give them the review and wording reports and the check's report,
if there was one, leaving out the decisions they list for the person, then the specs that now
disagree with the model, as the section above says. Then say how many questions there are: its open
questions, the decisions the reports list and any correction the check found not made or broken.
Say you will take them one at a time, rather than asking whether to, and ask the first only, as a
single question, giving any examples as possible answers rather than further questions; if the
person has said not to ask now, ask nothing. Name the count only, not the items: each comes up when
you reach it. List the reviewers' suggestions separately, as optional: they never hold the domain
model back. Leave committing to them.
