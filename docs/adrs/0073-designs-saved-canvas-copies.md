---
# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.
type: ADR
number: 0073
status: Accepted 👍
date: 2026-12-20
---

# Keep each design in the repository as a complete saved copy of its Claude Design canvas

## Question

In what form does the repository keep the agreed look of a product's screens?

## Decision

Chosen: a complete saved copy of the Claude Design canvas[^canvas] the design was made on, holding
every frame[^frame], image and font and its own copy of the canvas's page script[^script],
downloaded by Claude through the claude.ai artifacts connector[^connector], with nothing in the
repository pointing back to the canvas. Only this form shows the design exactly offline, keeps
the exact values a build needs, and can become a canvas again.

## Background

Teams agree how screens should look, but the lifecycle has nowhere to keep it, and words can say
what a screen holds but not how it looks. Designs are made on canvases the person doesn't control
and that may be deleted, so the agreed record has to live in the repository.

## Options

| Option | Outcome | Why |
| --- | --- | --- |
| A complete saved copy of the canvas | Chosen | Exact, offline, and editable again |
| A link to the canvas | Rejected | The canvas can vanish, change, or be closed to others |
| A picture of each frame | Rejected | Loses exact values and can't be edited again |
| Each frame flattened to plain HTML with no script | Rejected | Needs a browser to make and can't become a canvas again |
| A file from another design tool, such as Figma | Rejected | Adds a second tool and account |

## Consequences

- Good: a design opens offline in any browser, exactly as it was agreed.
- Good: nothing outside the repository can change or remove an agreed design.
- Good: a change starts from a new canvas made from the saved copy, in anyone's account.
- Bad: each design carries about 230 KB of page script that nobody can read or fix.
- Bad: making or changing a design needs claude.ai and the connector.
- Bad: we may keep the page script only because Anthropic includes it in every canvas export.

## Out of scope

- How a design is shown to the person in each place the plugin runs, which the skill decides.
- Sharing one copy of the page script between designs; each keeps its own for now.
- Comparing a design with the built product: a design is input to building, not a promise.
- Importing designs from other design tools.

## How we'll check

Applies to: any code that saves, changes or reads a design.

1. Test: saving a downloaded canvas writes every frame, image, font and the page script into the design's folder.
2. Test: a check of a saved frame finds every address in it that would load from the network.
3. Test: the status hook refuses a link to anywhere in a design's `design.md`.
4. Demonstration: a saved frame opens in a browser with the network off and looks as it did on the canvas.
5. Demonstration: a new canvas made from a saved copy looks the same as the canvas it was saved from.

## Open questions

None.

## Technical detail

**The folder.** Each design is `docs/designs/<subject>.design/`, holding `design.md` (status and
frames) and `canvas/`: `canvas.json`, one `*.dc.html` file per frame, `assets/` for images,
`fonts/` for fonts, and `support.js`, the page script as it was when saved.

**Downloading.** Claude lists the canvas's files and reads them with the connector's `read_file`,
giving `paths` for the `project/` files and the type's `artifact-type/dc-runtime.js`, which is
saved as `support.js`, and `read_asset` for each image a frame addresses as `/_blob/<id>`. A script
then writes the folder, saving each image under `assets/` named by its content's hash and rewriting
its address, and saving each Google Fonts stylesheet and its font files under `fonts/`. Nobody
presses the canvas's Export button, which only a person can.

**No link back.** `design.md` holds no canvas address or version. To change a design, Claude makes
a new canvas from the saved copy: it uploads the images, rewrites their addresses, and sends the
frames and `canvas.json`.

**Evidence.** On 2026-12-20 a canvas with two frames and one image was downloaded this way, byte
for byte. Both frames rendered in a headless browser with the network blocked, except for a Google
Fonts link, and a new canvas made from the saved files looked the same as the original. A frame
that left its font to the device drew without bold on a machine whose fallback font had none, so
fonts are saved with the design. The canvas's own HTML export holds the same page script, as
`support.js`, beside a README that calls the export a reference mockup to rebuild in the product's
own code.

[^canvas]: A Claude Design canvas is a page on claude.ai, made with Claude, where screens are laid
    out side by side and changed by hand or by asking Claude.
[^frame]: A frame is one screen of a design in one state, such as a basket with three items. The
    canvas calls it an artboard and keeps it as one HTML file.
[^script]: The page script is the JavaScript file a canvas serves with its frames to draw them.
[^connector]: The claude.ai artifacts connector is the tool through which Claude reads, writes and
    makes pages on claude.ai.
