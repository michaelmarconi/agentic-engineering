# Domain model rubric

Each check passes or fails. `/domain` reads this while writing; the domain model reviewer reads it
while checking, and quotes the domain model as evidence for every failure.

1. **Shape.** Its frontmatter holds only `type: Domain`; the domain model has no status, so no
   `status:`. Under a title naming the product, and nothing else, comes one sentence saying what the
   document covers.
   With more than one area, an Overview section comes next, holding one Mermaid `classDiagram` of
   the core concepts, names only, and a short paragraph saying how they fit together. Then come the
   areas, each a `##` section opening with one Mermaid `classDiagram`, then one `###` entry per
   concept in its diagram. Open questions comes last. Nothing explains the notation or how the
   document is built.
2. **Entry layout.** Every entry has, in this order: a short paragraph saying what the concept is and
   naming nothing it holds; a line introducing what it holds, then one bullet for each thing, its
   name in bold; one short paragraph of other facts, which keeps the two lists apart; and three bullets, `**Example:**`,
   `**Not to be confused with:**` and `**Avoid:**`, where one with several points gives each a
   sub-bullet. A concept whose box lists no more than two things may have one short paragraph in
   place of all that comes before the three bullets, whether or not it names them.
3. **Is, not happens.** Every definition says what something is. None says what happens, when, or
   what the product does in response, such as "a returned book goes back on the shelf" or "members
   are emailed when a loan is overdue": that belongs in a spec. A condition that tells one thing from another,
   such as "a loan past its return date", is a definition and passes; one that says what a thing
   waits for or what happens to it next, such as "where a request waits until the book comes back",
   fails.
4. **No data model.** No definition and no diagram names a type, a format, a limit, an identifier,
   a timestamp kept for the software's own sake, storage or any technology, such as "title: string",
   "at most 200 characters", "id" or "kept in SQLite". What a concept holds is named as the person
   would name it on paper, such as "due date".
5. **Diagrams match entries.** Every entry is a box in its own area's diagram, labelled with the
   entry's heading, and lists there what it holds. An entry's bullets for what it holds name the
   same things as its box, in the same order. Every other box is a bare name with an entry in
   some other area. A concept lists what it holds in its own area's diagram only.
6. **Lines say how many.** Every line between two boxes, other than a `<|--` "kind of" line, has a
   name and a count on each end, such as `"*" --> "0..1" : part of`.
7. **Diagrams stay small.** No diagram holds more than about ten boxes.
8. **One meaning each.** No concept has two entries, no two concepts mean the same thing, and no
   concept's name appears among another concept's words to avoid.
9. **Avoided words unused.** Outside the Avoid bullets, no sentence uses a word an entry says to
   avoid as a name for the concept it is avoided for.
10. **Nothing guessed.** The domain model states only what the person said or showed, or what an
    established method they named defines. It carries no guesses, hedges ("probably", "we assume",
    "likely") or inline markers such as [A] or [?]. A default the person did not give, such as how
    many of one thing another may have, is never stated as fact: it is a question, with that default
    proposed. Each question asks one thing.
11. **References.** The domain model does not refer to the brief, a spec, an ADR, a plan or a spike
    record in any way: no hyperlink, path or title. Those can change or be deleted without the
    domain model being touched, so the reference would go stale. It refers to outside material only
    by a web link, or by an identifier it has outside the repository, such
    as a ticket's number, given only as where something came from, with what matters stated in the
    domain model's own words. It never refers, by hyperlink, path or title, to material handed over in the
    conversation, to anything outside the repository, or to a file under `docs/` that is not a
    lifecycle document. Code is named only as plain text, such as a path in backticks, never linked.
    Naming the product in the title is not a reference to the brief.
12. **Proposed answers.** Each open question's "**Proposed:**" line makes one proposal, a single
    decision the person can accept in a word or replace, and its "**Why:**" line gives the reason,
    which the proposal does not repeat; a second proposal hidden in either line fails, since it
    belongs in a question of its own. The layout itself, a numbered heading, the context and a block
    quote holding both lines, is checked by the status hook, not here. Where only the person can
    know the answer, such as a name or what a concept holds, it proposes no guess: it says what
    would settle it. A default, such as a count, and a contradiction of the brief always propose an
    answer, as checks 10 and 13 say.
13. **Fits the brief.** No concept, relationship or count contradicts the brief's Goals, Out of
    scope or Constraints, such as a concept for payments when the brief puts taking payment out of
    scope. Concepts the brief doesn't mention never fail this check. A contradiction fails, and the
    writer puts it to the person, proposing one of its two answers: change the domain model to fit,
    or the person changes the brief. With no brief, this check passes.
