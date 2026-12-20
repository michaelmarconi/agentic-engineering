# `/design`

`/design` is the skill for making and changing the agreed look of a product's screens. It is one
step of [the lifecycle](../lifecycle.md); read that page first for the documents, skills and
agents it mentions.

## What a design is

A design shows how screens should look: which elements a screen holds, their words, images,
colours, type and arrangement, in each state that matters, such as an empty basket and a full one.
It is drawn, not written, so it settles what words describe badly, and it is agreed by a person
looking at it.

A design is input to building, not a promise. A spec says what the product must do, and every
example in it stays true and is checked. A design says what the screens are meant to look like
when they are built. Once a screen is built, the product itself shows its look, and a design that
no longer matches it is not a fault. So specs never refer to designs, and nothing checks the
product against one. Instead, the [plan](plan.md) for a piece of work names the parts of a design
to build against, and [`/build`](build.md) follows them as it builds. Once built, the plan records
which design the work used.

A design is a lasting document, like a spec: it is changed in place, git is its history, and it is
deleted when no longer wanted. It refers to no other document, and it depends on nothing outside
the repository: everything needed to show it is saved with it.

A design is not software design, such as which parts make up the product and how they talk to
each other. That is decided in an [ADR](adr.md).

## Where designs are made

Designs are made in a Claude Design canvas: a page on claude.ai where screens are laid out side
by side, each in its own frame, and changed by hand or by asking Claude.[^canvas] The canvas is
only where the work happens. Once a design is saved, the canvas is no longer needed and may be
deleted: the repository never refers to it, and a change starts from a new canvas made from the
saved copy. A new canvas is private to you; `/design` never shares it.

`/design` reaches canvases through the claude.ai artifacts connector, and needs it only to make a
canvas and to download one. Where the connector is not turned on, New and Change say so, say how to
turn it on, and stop before changing anything; so does Save, unless the canvas has already been
downloaded, since saving the downloaded files needs only the repository. Accept needs only the repository, and so
does every other skill: a teammate without the connector can look at a design, sign it off and
build against it, but not change it.

When you ask Claude for screen mockups or visual design in a repository that uses the lifecycle,
it suggests `/design`, and `/spec` does the same when a spec describes a screen that has no
design yet.

## Where designs live

The canvas is where you work on a design; the copy in the repository is the agreed one. Each
design is a folder, `docs/designs/<subject>.design/`, its subject two to five lowercase words of
its title joined by hyphens:

```
docs/designs/
  .gitattributes       tells GitHub to fold every canvas/ folder away in pull requests
  checkout-flow.design/
    design.md          status and frames
    canvas/            the canvas as saved
      canvas.json      how the frames are laid out, and any notes left on the canvas
      Main.dc.html     one file per frame
      Empty.dc.html
      assets/          the canvas's images
      fonts/           the fonts its frames use
      support.js       the canvas's page script, as it was when saved
```

The `canvas/` folder holds everything a frame needs, so any frame opens in a browser with no
network, and a new canvas can be made from it at any time. Each design keeps its own copy of the
page script, the one it was saved with, so saving one design never changes how another shows. The
folder's files are written only by `/design`'s save script: the canvas is where the design is
changed.

One design can cover screens of several specs, such as all of checkout. Its frames are named for
the screen and state they show, so a plan can name exactly the ones a piece of work builds.

## Anatomy of `design.md`

| Part | Holds |
|---|---|
| `type:`, `status:` and `date:` | `Design`, the kind of document, as every lifecycle document's frontmatter names it; `Draft 📝` or `Accepted 👍`; and the day the status last changed |
| Title | The design, in plain words |
| Frames | A table of each frame: its name, such as `checkout-flow/order-summary-empty`, its file in `canvas/` as plain text, and what it shows in words |
| Open questions | What only you can settle and chose to defer, each with a proposed answer; "None." before `Accepted 👍` |

A frame's name is the design's subject, a slash, then the frame's title on the canvas written in
lowercase words joined by hyphens, so "Order summary, empty" becomes `order-summary-empty`. It is
unique across the repository and stays the same when the canvas renames its files. If two frames'
titles give the same name, `/design` asks you to retitle one on the canvas before it saves. The
words under "Shows" say which screen and which state, such as "the basket with three items and a
total", never what the product must do: that belongs in a spec.

```markdown
---
type: Design
status: Accepted 👍
date: 2026-12-21
---

# Checkout flow

## Frames

Each frame is one screen in one state, saved as a page under `canvas/` that opens in a browser.

| Frame | File | Shows |
|---|---|---|
| `checkout-flow/order-summary` | `canvas/Main.dc.html` | The basket with three items, their prices and the total |
| `checkout-flow/order-summary-empty` | `canvas/Empty.dc.html` | The basket with nothing in it |

## Open questions

None.
```

## Statuses

```mermaid
stateDiagram-v2
    direction LR
    state "Draft 📝" as Draft
    state "Accepted 👍" as Accepted
    [*] --> Draft
    Draft --> Accepted: you sign off
    Accepted --> Draft: any change
```

- `Draft 📝`: being shaped.
- `Accepted 👍`: you have looked at the saved design as it stands and said it is the look to build,
  Open questions is empty, and the review (below) has passed with nothing left for you to decide.

Any change returns an `Accepted 👍` design to `Draft 📝`, whether it is to `design.md` or to the
saved copy. A plan is `Ready to build 🟢` only when each design it names is `Accepted 👍`, as
with its specs and ADRs. A plan may name designs and nothing else, for work that only changes how
screens look. If a design a plan names changes after you sign the plan off, the plan is no longer
settled: update it and sign it off again. Until then, `/build` lists the design among what isn't
signed off and builds only if you choose to. A design no longer wanted is deleted; git keeps the
history, and each built plan still records the design it used.

A plugin hook refuses a status change to `design.md` that these rules do not allow, as it does for
the other documents, and refuses any edit under a design's `canvas/` made with Claude's file tools;
`/design`'s save script writes those files itself. That script returns the design to `Draft 📝`,
with that day's date, whenever it saves.

## Using `/design`

Run `/agentic:design` and say what you want:

- **New:** start a design. `/design` first checks whether an existing design already covers those
  screens. Then it makes a canvas, drafts the screens you describe on it, and gives you its
  address. You and Claude work on the canvas until you are happy, in that session or another.
- **Change:** change a design. `/design` makes a new canvas from the saved copy, never reopening an
  old one, and gives you its address. You work on it as for a new design.
- **Save:** copy the canvas into the repository. `/design` asks for the canvas's address unless it
  made the canvas in the same session, and for a design not saved before, its title. It downloads
  every frame, image, note and the page script from the canvas, then its script saves them under
  `canvas/`, keeps the fonts its frames use as files, points each frame at the saved copies, writes
  `design.md` and returns it to `Draft 📝`. Then it has the design reviewed. Once the review has
  ended, it offers to delete the canvases it made for this design, since the next change starts
  from a new one; it deletes one only if you say so.
- **Accept:** mark a design `Accepted 👍` once you have looked at it and signed it off.

Each frame on the canvas becomes one frame of the design. When `/design` saves, it asks you to
describe in a few words any frame whose name doesn't make clear which screen and state it shows,
one question at a time, as [the lifecycle page](../lifecycle.md#asking-you-questions) says.

## Looking at a design

You always look at a design as saved in the repository, since the saved copy is what you sign off
and what gets built. In each place the plugin runs:

- **Claude Code command line and desktop:** `/design` names each frame's saved file for you to open
  in a browser. It opens with no network.
- **Claude project thread:** a thread can't show a saved frame, so `/design` makes a new canvas from
  the saved copy, as Change does, and links it. Where the connector isn't turned on, it draws each
  frame in a browser and attaches one picture per frame instead, and where the session has no
  browser either, it says so and names the saved files.

A canvas made this way is only a view of the saved copy, and a picture may lack something the
saved copy holds, such as a font the drawing browser can't show, so the saved files remain the
design. `design.md` itself is shown to you as
[Showing a file to you](../lifecycle.md#showing-a-file-to-you) says.

## Review

Every save runs `/design`'s offline check, a script that lists every address in a frame that would
load from the network. While the list is not empty, `/design` fixes the cause, usually a font or
image the save missed, and saves again. If it can't fix one, it stops, names the addresses left,
and starts no review.

Then `/design` has its reviewer agent (`agents/design-reviewer.md`) check the design against a
short list of pass-or-fail checks. Whether the design is right is a matter of taste, which only you
can judge when you sign it off, so the checks cover only what can be read from the saved files:

- **The record is whole.** Every frame in `design.md` has its file in `canvas/`, every frame in
  `canvas/canvas.json` is listed, each frame's name is unique, and each says which screen and state
  it shows.
- **It stands alone.** No file links to claude.ai or needs anything online, and every font a frame
  uses is saved in `fonts/` rather than left to the device, which would show it differently on
  each one.
- **It makes no promises.** Neither `design.md`, nor the words shown in a frame, nor a note left
  on the canvas sets a rule for how the product behaves, such as "the button is disabled until the
  form is valid": that belongs in a spec.
- **It can be used by everyone,** as far as the frames' code states it. Where a frame sets both a
  text colour and the colour behind it, they contrast enough to read; where it sets a control's
  size, the control is big enough to tap; and a control shown only as an icon has a label for
  screen readers. These faults are cheaper to fix in a design than after building.

The reviewer also raises, for you to decide, any saved image that looks like a real person's photo
or a customer's data, since the repository may be public.

Beside the reviewer, the language checker agent (`agents/language-checker.md`) reads `design.md`
for words a newcomer could not follow, by the [Plain words](../lifecycle.md#plain-words) rule. The
review then runs as [Review process](../lifecycle.md#review-process) says: `/design` corrects what
both find once, the correction checker agent (`agents/correction-checker.md`) checks the
corrections, and you get the design, shown as above, and the reports, with each question to
settle. A fault in a frame is corrected on a canvas made from the saved copy and saved again. That
save is part of the correction, not a new start: it leads to the correction checker, never to
another full review, and the checker is given the frames as reviewed beside `design.md`, so it sees
what changed in either.

[^canvas]: A Claude Design canvas is an artifact, a page made with Claude and kept on claude.ai,
    built from its Design template, a ready-made kind of page for laying out screens. It keeps each
    frame, called an artboard there, as an HTML file run by the canvas's own page script, which is
    why that script is saved with the frames. Anthropic ships the same script in every canvas export for people to keep, which is
    what lets the plugin save it in a repository.
