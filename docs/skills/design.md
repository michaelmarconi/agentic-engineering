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
deleted when no longer wanted. It refers to no other document.

A design is not software design, such as which parts make up the product and how they talk to
each other. That is decided in an [ADR](adr.md).

## Where designs are made

Designs are made in a Claude Design canvas: a page on claude.ai where screens are laid out side
by side, each in its own frame, and changed by hand or by asking Claude.[^canvas] A new canvas is
private to you; `/design` never shares it, and you share it from claude.ai if you want others to
see it.

`/design` reaches canvases through the claude.ai artifacts connector, and only its New, Change
and Save steps need it. Where the connector is not turned on, those steps say so, say how to turn
it on, and stop before changing anything. Accept needs only the repository, and so does every
other skill: a teammate without the connector can build against a design and sign it off, but not
change it.

In each place the plugin runs:

- **Claude Code command line and desktop:** the connector is there when Claude Code is signed in
  to a claude.ai account with connectors turned on. `/design` gives you the canvas's address to
  open in a browser.
- **Claude project thread:** the connector is there when the project's account has it turned on.
  `/design` links the canvas in its reply.
- **Everywhere:** you look at a design on its canvas, which shows exactly what was saved, since
  `/design` records the canvas's version when it saves and saves every frame as that version holds
  it. `design.md` itself is shown to you as
  [Showing a file to you](../lifecycle.md#showing-a-file-to-you) says.

When you ask Claude for screen mockups or visual design in a repository that uses the lifecycle,
it suggests `/design`, and `/spec` does the same when a spec describes a screen that has no
design yet.

## Where designs live

The canvas is where you work on a design; the copy in the repository is the agreed one. Each
design is a folder, `docs/designs/<subject>.design/`, its subject two to five lowercase words of
its title joined by hyphens:

```
docs/designs/
  checkout-flow.design/
    design.md          status, the canvas it came from, and its frames
    canvas/            the canvas as saved
      canvas.json      how the frames are laid out
      Main.dc.html     one file per frame
      Empty.dc.html
      assets/          the canvas's images
      fonts/           the fonts its frames use
      support.js       the canvas's page script, as it was when saved
```

The `canvas/` folder holds everything a frame needs, so any frame opens in a browser with no
network, and a new canvas can be made from it at any time. The page script is a fixed copy, so a
frame shows the same later even after claude.ai changes its canvases. The folder's files are
written only by `/design`, never by hand: the canvas is where the design is changed.

One design can cover screens of several specs, such as all of checkout. Its frames are named for
the screen and state they show, so a plan can name exactly the ones a piece of work builds.

## Anatomy of `design.md`

| Part | Holds |
|---|---|
| `status:` and `date:` | `Draft 📝` or `Accepted 👍`, and the day the status last changed |
| Title | The design, in plain words |
| Source | The address of the canvas it was last saved from, the canvas's version then, and the day it was saved |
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

## Source

Saved on 2026-12-21 from https://claude.ai/artifact/Xk2pQ7rT9wLmN4vB8cJd3s, version
1797779945-a327.

## Frames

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
- `Accepted 👍`: you have looked at the design as it stands and said it is the look to build, Open
  questions is empty, and the review (below) has passed with nothing left for you to decide.

Any change returns an `Accepted 👍` design to `Draft 📝`, whether it is to `design.md` or to the
saved canvas. A plan is `Ready to build 🟢` only when each design it names is `Accepted 👍`, as
with its specs and ADRs. If a design a plan names changes after you sign the plan off, the plan is
no longer settled: update it and sign it off again. Until then, `/build` lists the design among
what isn't signed off and builds only if you choose to. A design no longer wanted is deleted; git
keeps the history, and each built plan still records the design it used.

A plugin hook refuses a status change to `design.md` that these rules do not allow, as it does for
the other documents, and refuses any edit under a design's `canvas/` made other than by
`/design`'s save script. That script returns the design to `Draft 📝`, with that day's date,
whenever it saves.

## Using `/design`

Run `/agentic:design` and say what you want:

- **New:** start a design. `/design` first checks whether an existing design already covers those
  screens. Then it makes a canvas, drafts the screens you describe on it, and gives you its
  address. You and Claude work on the canvas until you are happy, in that session or another.
- **Change:** change a design. `/design` opens the canvas named under Source if it is yours and its
  version is still the one Source records; otherwise it makes a new canvas from the saved copy. You
  work on it as for a new design.
- **Save:** copy the canvas into the repository. For a design not saved before, `/design` asks for
  the canvas's address and the design's title. It reads every frame, image and the page script from
  the canvas, saves them under `canvas/`, keeps the fonts its frames use as files, points each
  frame at the saved copies, writes `design.md` and returns it to `Draft 📝`. Then it has the
  design reviewed.
- **Accept:** mark a design `Accepted 👍` once you have looked at it and signed it off.

Each frame on the canvas becomes one frame of the design. When `/design` saves, it asks you to
describe in a few words any frame whose name doesn't make clear which screen and state it shows,
one question at a time, as [the lifecycle page](../lifecycle.md#asking-you-questions) says.

## Review

Before the review starts, `/design` runs its offline check, a script that lists every address in a
frame that would load from the network. While the list is not empty it fixes the cause, usually a
font or image the save missed, and saves again; it starts the review only once the list is empty.

Then `/design` has its reviewer agent (`agents/design-reviewer.md`) check the design against a
short list of pass-or-fail checks. Whether the design is right is a matter of taste, which only you
can judge when you sign it off, so the checks cover only what can be read from the saved files:

- **The record is whole.** Every frame in `design.md` has its file in `canvas/`, every frame in
  `canvas/canvas.json` is listed, each frame's name is unique, and each says which screen and state
  it shows. The saved copy is compared with the canvas itself only when it is saved.
- **It makes no promises.** Neither `design.md`, nor the words shown in a frame, nor a note left
  on the canvas sets a rule for how the product behaves, such as "the button is disabled until the
  form is valid": that belongs in a spec.
- **It can be used by everyone,** as far as the frames' code states it. Where a frame sets both a
  text colour and the colour behind it, they contrast enough to read; where it sets a control's
  size, the control is big enough to tap; and a control shown only as an icon has a label for
  screen readers. These faults are cheaper to fix in a design than after building.

Beside the reviewer, the language checker agent (`agents/language-checker.md`) reads `design.md`
for words a newcomer could not follow, by the [Plain words](../lifecycle.md#plain-words) rule. The
review then runs as [Review process](../lifecycle.md#review-process) says: `/design` corrects what
both find once, the correction checker agent (`agents/correction-checker.md`) checks the
corrections, and you get the design, the canvas's address and the reports, with each question to
settle. A fault in a frame is corrected on the canvas and saved again, so the saved copy never
differs from the canvas it came from. That save is part of the correction, not a new start: it
leads to the correction checker, never to another full review, and the checker is given the frames
as reviewed beside `design.md`, so it sees what changed in either.

[^canvas]: A Claude Design canvas is a claude.ai artifact built from its Design template, a
    ready-made kind of page for laying out screens. It keeps each frame, called an artboard there,
    as an HTML file run by the canvas's own page script, which is why that script is saved with the
    frames.
