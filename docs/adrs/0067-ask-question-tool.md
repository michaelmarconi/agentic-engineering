---
# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.
type: ADR
number: 0067
status: Accepted 👍
date: 2026-12-10
---

# Ask on the question tool wherever there is one, reminded just before asking

## Question

How does a skill make sure each question it puts to the person arrives as a card[^card] wherever
the session can show one?

## Decision

Chosen: the rule for how a skill asks picks by the tool the session has, not by the program it runs
in, and plugin hooks repeat that rule whenever a question is likely to be asked:

- With the question tool[^tool], the question is asked on it, with no closing line of answers;
  own answers go in the tool's typed box, not a "My own answer" button.
- With a decision card[^decision] instead, it is asked in words, then on the card.
- With neither, the question ends with the line "Accept, give your own answer, ignore or defer?".
- The answer the skill proposes is one sentence, never a list.
- Reminders come when an asking skill starts, after each helper agent, and with the person's
  messages once questions have begun.

Hooks cannot see a session's tools, so only reminders suit every program.

## Background

Skills asked in plain text where the question tool existed, and the desktop app then drew buttons
for only two of the four answers: accept, own answer, ignore and defer. The rule also tied Claude
project threads to the decision card, though a thread on the person's own computer has the tool
instead.

## Options

| Option | Outcome | Why |
| --- | --- | --- |
| A rule keyed on the tool, plus reminders before asking | Chosen | Works alike in every program and harms none |
| The rule alone, with no hook | Rejected | It was not always followed, as after side conversations |
| A hook sending the agent back after asking in plain text | Rejected | With no question tool, the agent ended with an empty reply |
| That hook, skipped where settings hint at no question tool | Rejected | The hints are undocumented and unclear across programs |
| A reminder only after a question asked in plain text | Rejected | It fixes only later questions |

## Consequences

- Good: one rule gives a card in every program that can show one.
- Bad: a reminder makes the tool likely, not certain; plain-text questions can still happen.
- Bad: each reminder adds a few dozen words, even where no question follows.

## Out of scope

- The rest of [ADR 0049](0049-review-once-check-changes.md) and
  [ADR 0060](0060-open-findings-check-changed.md), whose "My own answer" option this replaces.
- How answers are saved for the correction checker, as [ADR 0050](0050-checker-hook-answers.md) and
  [ADR 0064](0064-keep-chat-messages-after-check.md) decided.
- Unattended runs, such as tests of the skills, which can only ask in plain text.

## How we'll check

Applies to: how every asking skill asks the person, and the hooks that remind it.

1. Test: a script test checks each asking skill holds the rule word for word.
2. Test: unit tests check which events get the reminder and which do not.
3. Demonstration: in the command line, a reviewed draft's first question arrives on the question tool.
4. Demonstration: after merge, the same in the desktop app and a thread on the person's computer.

## Open questions

None.

## Technical detail

**The rule.** `ASK_RULE` in `scripts/skill_check.py`, held word for word by every asking skill, and
the plugin's shared rules on asking and on ending a review say, in this order:

1. With `AskUserQuestion`: write the question's four parts in text (a bold "Question n of m" line,
   the context, a quote holding the proposal and its reason, and the question itself), then ask the
   same question on the tool, the proposal as the first option marked "(Recommended)", and end the
   text with no line of answers, even where other instructions say to end on a plain-text question.
   A document's question offers Accept, Ignore and Defer; the person's own answer goes in the tool's
   typed box.
2. Otherwise, with a decision card: ask in words, ending with the closing line, then post the card
   offering Accept, Ignore and Defer, as before; the card has no typed box, so an own answer is
   typed as a message, as the closing line invites.
3. Otherwise: end with the closing line "Accept, give your own answer, ignore or defer?".

The "Proposed:" line is one sentence, never a list. The shared rules gain one filled-in example of
an asked question.

**Why no "My own answer" option.** On 2026-12-10 the tool's own typed option opened a text box in the
command line ("Type something else"), the desktop app and a thread on the person's computer
("Other"), and returned the typed words as the answer, word for word. Picking a "My own answer"
option instead saves only those words; what the person
then types is kept only after a check ([ADR 0064](0064-keep-chat-messages-after-check.md)), and a
review with nothing to correct runs none. The tool's own typed box returns the typed text as the
answer, which `review_relay.py` saves at once.

**The reminders.** One note, "If you ask the person a question now, ask it on AskUserQuestion if you
have it, your proposal first and marked Recommended, with no line of choices in your text; otherwise
as the asking rule says. The Proposed line is one sentence.", is added:

- when an asking skill starts: a hook on the `Skill` tool, for brief, spec, adr, plan, spike,
  practices and build;
- on each message the person sends, when a "**Question n of m:" line is among the agent's recent
  turns;
- after every helper agent, as one sentence in the existing `progress_nudge.py` note.

**Evidence**, tried on 2026-12-10:

| Program | Question tool | Decision card | What the person saw |
| --- | --- | --- | --- |
| Command line, Claude Code 2.1.341 | Yes | No | A picker with a "Type something else" option |
| Desktop app | Yes | No | A card with Other, Skip and Submit; for the closing line, only Accept and Defer buttons |
| Claude project thread on the person's computer, Claude Code 2.1.339 | Yes | No | A card in the thread |
| Claude project thread in the cloud | No | Yes | A card with 2 to 4 options |
| Run with nobody to answer (`claude -p`, evals) | No | No | Text only |

A Stop hook that blocked a turn ending on the closing line was tried in a run with nobody to answer:
the agent, with no question tool, ended with an empty reply and Claude Code forced a further turn.
The Stop hook's input and the session record list no tools, and a child session inherits its
parent's environment variables.

[^card]: A card is a box the app draws with the question and a button for each answer.
[^tool]: The question tool is the tool Claude Code gives the agent for asking with listed options and a box to type an own answer.
[^decision]: A decision card is the card a Claude project thread run in the cloud can post; it has no question tool.
