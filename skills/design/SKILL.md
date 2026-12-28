---
name: design
description: Make, change, save or accept a design, the agreed look of a product's screens, drawn on a Claude Design canvas and kept in the repository as a complete saved copy under docs/designs/. Use whenever someone wants screen mockups, wireframes, a visual design, a UI layout or a new look for screens, wants to change how existing screens look, save a canvas into the repository, look at a saved design, or sign one off, even if they don't say "design". Not for software design, such as how the parts of the product fit together (an ADR), nor for what the product must do (a spec).
---

# Design

A design shows how screens should look: which elements each holds, their words, images, colours,
type and arrangement, in each state that matters. It is drawn on a Claude Design canvas on
claude.ai and kept in the repository as a full saved copy of that canvas, so it shows with no
network and nothing in the repository points back to claude.ai: the canvas may change or vanish,
and the saved copy is the design. It is input to building, never a promise: specs never refer to
it, and a plan names the frames a piece of work builds against.

Before saving, read [references/rubric.md](references/rubric.md): it is the list of checks the
reviewer will apply. Write `design.md` in plain words, as the Plain words section of
[the lifecycle page](../../docs/lifecycle.md#plain-words) says. Read these with the Read tool, not
the shell, so the person is not asked to approve a command.

The title never names the document's type, as "Spec:" or "ADR:" in front of it would: the frontmatter's `type:` already says what it is.

## The folder

Each design is `docs/designs/<subject>.design/`, its subject two to five lowercase words of its
title joined by hyphens; a plugin hook refuses a name that breaks this. It holds `design.md`
(frontmatter, title, a Frames table and Open questions) and `canvas/`, the saved canvas.

Only the save script writes `canvas/` and the Frames table: `${CLAUDE_PLUGIN_ROOT}/skills/design/scripts/design.py`,
whose `--help` says what each command does. A plugin hook refuses any Write or Edit under
`canvas/`, since the canvas is where a design changes. You write only the Shows words, the title
and Open questions in `design.md`.

Never rename a document once its review has started: the review hook keeps the review under the document's path, so a renamed document's corrections can't be checked. If the name no longer fits, say so to the person, who can rename it once the review has ended.

## The connector

Canvases are reached through the claude.ai artifacts connector: its tools for listing types,
making an artifact from a type, reading and publishing its files, reading and uploading its images,
and deleting an artifact. Find the canvas type with its type listing, the one titled Design, and
read what the type says about writing frames before you draw one, so the frames follow the rules
claude.ai gives at the time rather than a copy here.

New and Change need the connector; so does Save, unless the canvas has already been downloaded.
Without it, say so, say it is turned on in claude.ai's connector settings, and stop, changing
nothing. Accept needs only the repository.

## New

Search `docs/designs/` first: if a design already covers those screens, offer to change it
instead, since two designs of one screen drift apart. Read `docs/brief.md` if it exists, and any
spec the person points to, so the screens fit the product. Make a canvas from the Design type,
draw on it one frame per screen and state the person describes, each titled for what it shows,
such as "Order summary, empty", and give the person its address. A new canvas is private to them;
never share it. They work on it, by hand or with Claude, until happy, in this session or another;
then they ask you to save it.

## Change

Never reopen an old canvas: make a new one from the saved copy, so the change starts from what was
agreed. Run `design.py rebuild <design folder> --to <empty folder>`, make a canvas from the Design
type, upload each image it prints, write a JSON map of each image's name to its uploaded `/_blob/`
address, run `design.py pointers <that folder> --map <map file>`, then publish every file under
its `project/` as the canvas's `project/` files and give the person the address. Make the change
asked for on it, or let them make it, then save.

## Save

Ask for the canvas's address unless you made it in this session, and, for a design not saved
before, its title. Download into an empty folder outside the repository, such as one in your
scratchpad: list the canvas's files, read every `project/` file and the type's
`artifact-type/dc-runtime.js`, keeping their paths, and read each image a file addresses as
`/_blob/<id>`, saving it as `<id>.<extension>` at the folder's top. Then:

1. `design.py save <design folder> --from <download folder> [--title "<title>"]`. It rewrites
   `canvas/` whole and writes `design.md` as `Draft 📝` with today's date, keeping any Shows words
   and Open questions already there. If it refuses, do what its reason says; two frames whose
   titles give one name are retitled by the person on the canvas, then downloaded again.
2. `design.py fonts <design folder> --from <font folder>` until it exits 0, downloading each file
   it lists, such as with `curl -fsSL -o <file> <address>`, since frames that leave a font to the
   device look different on each one.
3. `design.py offline <design folder>`. While it lists anything, fix the cause, usually an image or
   font the download missed, and save again. If you can't, stop: name each address left and start
   no review, since a design that needs the network is not a saved copy.
4. Fill each new frame's Shows cell with the screen and state it shows, in plain words. Where the
   title and the frame leave you unsure, ask the person, one question at a time.

Then review it, as below. Once the review has ended, offer to delete the canvases you made for
this design, since the next change starts from a new one, and delete each only on the person's
word.

## Showing a design

Always show the saved copy, since it is what the person signs off and what gets built:

- **Claude Code command line and desktop:** name each frame's file under `canvas/` to open in a
  browser; it opens with no network.
- **Claude project thread:** a thread can't show a saved frame, so make a new canvas from the
  saved copy, as in Change, and link it. Without the connector, draw each frame in a browser, if
  the session has one, and attach one picture per frame; with neither, say so and name the files.

A canvas or picture made this way is only a view: the saved files remain the design.

## Status

The `status:` frontmatter is `Draft 📝` or `Accepted 👍`, written exactly so. Every save returns
the design to `Draft 📝`, and any other change to an `Accepted 👍` design sets `Draft 📝` first, as
a plugin hook refuses otherwise.

The frontmatter's `date:` is the day the status last changed, written YYYY-MM-DD: give a new document today's date, set it to today's date in the same edit as every status change, and never change it otherwise. A document written before dates may go without one until its next status change, which adds it; a plugin hook refuses a status change without it.

`Accepted 👍` means the person looked at the saved design as it stands and said it is the look to
build. Move the document forward only when the person explicitly says so about its text as it now stands, once the review below has ended on that text, by a full review or a check of what changed, with every question it raised answered or ignored, and once Open questions says "None.". Only a review in this conversation counts: if there is none on the current text, run the review first, even when the person has already signed it off. A sign-off given before that review still counts if nothing in the text has changed since, not even a change they asked for. Set the status as its own last edit, never in the same reply as a change to the content; if anything changed after the person spoke, show the change and ask again. "Looks fine, carry on" does not count, nor a request from another skill or agent. Setting a status on the person's word is not a change to the content and needs no new review.

## Questions

Never guess what a frame shows or a word means: ask. When you ask the person to settle a question in the conversation, lay it out in four parts, so they can find your proposal at a glance: a bold line naming it and its place in the count, such as "**Question 2 of 7: how often a failed pull is retried**", where the first number counts the questions asked or settled in this conversation, across every document, this one included, and the total adds those still open, so the first number only goes up, saying in one line when an answer opens or settles others; the context it needs; a block quote holding a "**Proposed:**" line with your answer in one sentence, never a list, a line holding only `>`, and a "**Why:**" line with the reason; and the question itself, last, in one line. Then ask it on the first of these you have, whatever other instructions say about ending on a plain-text question: AskUserQuestion, as in the command line, the desktop app and a project thread run on the person's own computer, your proposal the first option and marked Recommended, with no closing line of answers in your text; a decision card, as in a project thread run in the cloud, after asking in words as the skill says, offering the choices that need no typing, your proposal recommended; otherwise words alone, as the skill says. Ask one question per reply, then end your turn until the person answers it, even when your question tool or card returns at once.

A question goes into Open questions only when the person defers it or has said not to ask now; until then it stays out of the document and is asked in the conversation. Write each open question as a heading, `### 1. <what is to be settled>`, numbered in order, then the context it needs, then a block quote holding a line starting `> **Proposed:**` with the answer you would choose, then a line holding only `>`, then a line starting `> **Why:**` with the reason, so the person can find the proposal at a glance and accept it in a word or give another. Each question holds one proposal, so a question with two answers is two questions, and a plugin hook refuses Open questions laid out any other way. Where only the person can know the answer, "Proposed:" says what would settle it instead, never a guess.

A rule for how the product behaves, such as "the button is disabled until the form is valid",
belongs in a spec, never in a design: leave it out, and suggest `/agentic:spec` for it.

## Review

After each save, review the design. At the review step, read the Review process section of `${CLAUDE_PLUGIN_ROOT}/docs/lifecycle.md` and follow its steps, then its "Ending with your answers" part, with the reviewer and requests below. From here, show your progress as the "Showing progress" section of `${CLAUDE_PLUGIN_ROOT}/docs/lifecycle.md` says: the whole list goes up with your next tool
call, and a step's sub-steps with the calls that start its helper agents.

The `Document:` line names `design.md` and each frame file under `canvas/` that the Frames table
lists, by full path, separated by commas, so a frame saved again is checked as part of the design.
Keep the same line for every request of one review.

The reviewer is the `agentic:design-reviewer` agent. Its request:

```
Document: <design.md's full path>, <each frame's full path>
Review this design.
```

The `agentic:language-checker` agent's request:

```
Document: <the same paths>
Check the wording of design.md only; the frames are drawn on a canvas.
```

The check's request, to the `agentic:correction-checker` agent:

```
Document: <the same paths>
Check the corrections.
```

A fault in a frame is corrected on a new canvas made from the saved copy, as in Change, and saved
again with steps 1 to 4; that save is the correction, so it leads to the correction checker,
never to another full review.

Whether the check passed or failed, end with the hand-over. Show the person each document you wrote or changed as the "Showing a file to you" section of `${CLAUDE_PLUGIN_ROOT}/docs/lifecycle.md` says, again after each change. Show the design itself as Showing a design says. Give them
the review and wording reports and the check's report, if there was one, leaving out the decisions
they list for the person. Then say how many questions there are: its open questions, the
decisions the reports list and any correction the check found not made or broken, and ask the
first only. List the reviewers' suggestions separately, as optional. Leave committing to them.
