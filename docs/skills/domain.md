# `/domain`

`/domain` is the skill for writing and changing the product's domain model. It is one step of
[the lifecycle](../lifecycle.md); read that page first for the documents, skills and agents it
mentions.

## What a domain model is

The domain model names the concepts the product works with, what each one means, what it holds and
how they relate. A product has one, at `docs/domain.md`. It is edited in place, and git is its
history. Like the brief, it has no status: it is never signed off as finished, only kept true as
the product's concepts settle and change.

It comes after the [brief](brief.md) and before the [specs](spec.md) that use its words. Writing
the concepts down first means each small spec can rely on them instead of working out again what a
member, a book or a loan is.

The domain model says what things are, never what happens. A sentence that says what happens,
such as "a returned book goes back on the shelf", belongs in a spec. What a concept holds is named in the
words a person would use if the product were kept on paper, such as a book's title and author.
How the software stores it, its types, identifiers and tables, is the data model: decided in
[ADRs](adr.md) and kept in the code.

## Anatomy

| Part | Holds |
|---|---|
| Title and summary | The product's name, then one sentence on what the document covers |
| Overview | With more than one area: one diagram of the core concepts, names only, and a short paragraph on how they fit together |
| Areas | One section per part of the product, each opening with a diagram of its concepts and how they connect, a UML class diagram[^larman]: what each holds, how they relate and how many of each sit on either end |
| Concept entries | Under its area, each concept's definition, a list of what it holds, other facts, then an example, the concept it is most easily confused with, and the words not to use for it[^ddd] |
| Open questions | What is not known yet, each with a proposed answer or what would settle it |

Diagrams show how the concepts connect. An entry lists everything its concept holds, in the diagram's
order, with a few words where a name doesn't explain itself, so you can read it without the diagram.
A concept that holds no more than two things can have one short paragraph instead, which may leave
them to the diagram. A model written before this layout moves to it the next time `/domain` changes
it. Each
diagram stays small, at about ten concepts, and a concept lists what it holds in one diagram only.
`/domain` proposes the areas and draws them; you can regroup them, and it keeps your grouping.

## Using `/domain`

Run `/domain` and say what you want: a new domain model, or a concept to add, rename or change.

- **Drafts from the conversation.** It drafts from what you said and what you point it to, reads
  the existing domain model, the brief and the specs, whose words are the first candidates for
  concepts, and, where your product follows an established method
  you name, such as double-entry bookkeeping, draws on what that method means by its terms. It does not
  read the code on its own, since what a repository stores today can quietly pass for what the
  product means.
- **Agrees the areas first.** Before writing any entry, it plays back the areas and the concepts
  in each and asks whether they are right, unless you asked it to write the whole model now.
- **Fits the brief.** A concept that contradicts the brief, such as payments when the brief puts
  taking payment out of scope, is put to you: change the model, or change the brief with `/brief`.
- **Keeps other stages out.** Behaviour, rules and limits you can see go in a spec, so it suggests
  `/spec`; types, storage and identifiers go in an ADR, so it suggests `/adr`, and never asks you a
  technical question itself.
- **One question at a time.** When there are questions, it tells you how many there are and asks
  them one at a time, each with a proposed answer, as
  [the lifecycle page](../lifecycle.md#what-every-document-shares) shows.
- **Lists the specs a change affects.** Specs never refer to the domain model: each states the
  concepts it relies on in its own words, so a spec stays as you accepted it. After a change,
  `/domain` searches the specs for each changed concept, its old name and its words to avoid, and
  lists every spec that now disagrees, quoting both. It changes no spec: you settle each by
  changing the spec with `/spec`, or the model. [`/spec`](spec.md) checks each spec it writes
  against the model too, and [`/audit`](audit.md) checks the accepted specs against it at any time.

## Review

Before you see the domain model, `/domain` has its reviewer agent (`agents/domain-reviewer.md`)
check it against a short list of pass-or-fail checks: every entry has the same layout, every
definition says what something is rather than what happens, nothing names a type, an identifier or
a technology, nothing contradicts the brief, the diagrams and the entries name the same concepts, every relationship says how many
of each sit on either end, and no word it says to avoid is used. Beside the reviewer, the language
checker agent (`agents/language-checker.md`) reads it for words a newcomer could not follow, by the
[Plain words](../lifecycle.md#plain-words) rule. The review then runs as
[Review process](../lifecycle.md#review-process) says: `/domain` corrects what both find once, the
correction checker agent (`agents/correction-checker.md`) checks the corrections, and you get the
domain model with the reports and each question to settle.

The reviewer cannot tell whether the domain model matches what you meant, so read the draft before
you rely on it.

[^larman]: Craig Larman, [Applying UML and Patterns, chapter 10: Domain Model: Visualizing Concepts](https://www.oreilly.com/library/view/applying-uml-and/0130925691/0130925691_ch10lev1sec1.html),
    Prentice Hall, 2001. We take its domain model as a "visual dictionary": a class diagram of the
    concepts, their attributes and their associations, with no operations and no software classes.
[^ddd]: Eric Evans, [Domain-Driven Design Reference](https://domainlanguage.com/wp-content/uploads/2016/05/DDD_Reference_2015-03.pdf),
    Domain Language, 2015. We take its ubiquitous language, one vocabulary shared by the people
    and the software. The words to avoid come from Matt Pocock's
    [domain-modeling skill](https://github.com/mattpocock/skills/blob/main/skills/engineering/domain-modeling/SKILL.md).
