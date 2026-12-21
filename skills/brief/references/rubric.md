# Brief rubric

Each check passes or fails. `/brief` reads this while writing; the brief reviewer reads it while
checking, and quotes the brief as evidence for every failure.

1. **Shape.** Its frontmatter holds only `type: Brief`; the brief has no status, so no `status:`. Under a title naming the
   product comes one sentence saying what it is and why it exists, then at least the sections
   Problem, Who it's for, Goals, Out of scope, Constraints and Open questions, in that order
   relative to each other. Further sections, such as "Safety and security" or "Risks", may go
   wherever they fit before Open questions, which comes last, and every other check applies to
   them too. If the person has not named the product, the title describes it and its name is a
   question for the person.
2. **Whole product.** Every section speaks for the product as a whole. Nothing describes how
   one capability behaves, such as a rule, a limit or what one screen does: that belongs in the
   capability's spec. Nor does the brief list features; specs are the list.
3. **Problem, not solution.** Problem says who has the problem and what they do today, and does
   not mention the solution, not even in passing, such as the app, screen or feature that will
   fix it. While the person has not told you, a Problem that says so passes.
4. **People with roles.** Who it's for names each user or other person involved, what their role
   is, and how often they hit the problem. A missing role or frequency passes only where the section says it is not known yet.
5. **Measurable goals.** Each goal names something that can be observed or counted, and how,
   such as "support emails with attachments fall from 300 a week to under 50, counted in the
   help desk". A vague goal ("make it easier") fails, unless it says its measure is not known yet.
6. **Out of scope is named.** Out of scope lists at least one thing the product will not be or
   do. While the person has not said, a section that says so passes.
7. **What, not how.** Nothing chooses a technology, library, data structure or design: those
   belong in ADRs (architecture decision records). Constraints holds only hard
   limits the person stated for the whole product, such as a law, a deadline or a system it
   must work with.
8. **Nothing guessed.** The brief states only what the person said or showed. It carries no
   guesses, hedges ("probably", "we assume", "likely") or inline markers such as [A] or [?]: an assumption is a question the person can confirm, such as "Is it right that support
   staff are the main users?". Each question asks one thing.
9. **References.** The brief does not refer to the domain model, a spec, an ADR, a plan or a spike record in any way:
   no hyperlink, path or title. Those can change or be deleted without the brief being touched, so
   the reference would go stale. The brief refers to outside material only by a web link, or by an identifier it has outside the repository, such
   as a ticket's number, given only as where something came from, with what matters stated in the
   brief's own words. It never
   refers, by hyperlink, path or title, to material handed over in the conversation, to anything
   outside the repository, or to a file under `docs/` that is not a brief, domain model, spec, ADR, plan or spike
   record: such material can change or vanish without the brief being touched, so what matters from
   it is stated in the brief's own words. Code is named only as plain text, such as a path in
   backticks, never linked. Naming the product is not a reference to the domain model, whose title
   names it.
10. **Proposed answers.** Each open question's "**Proposed:**" line makes one proposal, a single
    decision the person can accept in a word or replace, and its "**Why:**" line gives the reason,
    which the proposal does not repeat; a second proposal hidden in either line fails, since it
    belongs in a question of its own. The layout itself, a numbered heading, the context and a block
    quote holding both lines, is checked by the status hook, not here. Where something the person
    said or showed points to an answer, the proposal is that answer. Where nothing does, such as who
    the users are when the person has not said, it proposes no guess: it says what would settle it,
    such as "tell me who handles these requests today".