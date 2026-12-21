# Design rubric

Each check passes or fails. `/design` reads this while saving a design; the design reviewer reads
it while checking, and quotes the files as evidence for every failure. A design is
`docs/designs/<subject>.design/`: `design.md` and the saved canvas under `canvas/`. Whether the
design looks right is a matter of taste that only the person judges when signing it off, so these
checks cover only what can be read from the saved files.

1. **Record whole.** `design.md` has frontmatter with `type: Design`, `status:` set to `Draft 📝`
   or `Accepted 👍`, emoji included, and `date:` as YYYY-MM-DD; a `# ` title naming the design in
   plain words, never its type; then `## Frames` and `## Open questions`, in that order, and
   nothing else. Frames is a table with the columns Frame, File and Shows. Every row's file exists
   under `canvas/`, every frame `canvas/canvas.json` lists has a row, each frame's name is
   `<subject>/<words>` and unique, and each Shows cell says in plain words which screen and which
   state the frame shows, such as "the basket with nothing in it", so a plan can pick the frames
   it builds without opening them. A Shows cell that repeats the name, or names no state where the
   design has two frames of one screen, fails.
2. **Stands alone.** Nothing under `canvas/` or in `design.md` links to claude.ai, names a canvas
   or its address, or loads anything from the network: every `src`, stylesheet, `url()` and
   `@import` points at a file under `canvas/`. Some addresses load nothing and pass: a link a frame
   shows, a `preconnect` or `dns-prefetch` hint, the `data-source-href` note the save keeps for
   rebuilding, and the addresses inside `canvas/support.js`, the canvas runtime, which it uses only
   when its own bundled code is missing; but a frame that imports a `.jsx` file makes it load Babel
   from the network, and fails. Every font a frame names first has its files under `canvas/fonts/`
   and an `@font-face` that points at them, since a font left to the device shows differently on
   each one; a generic family such as `sans-serif` named only as a fallback after a saved font
   passes.
3. **No promises.** Neither `design.md`, nor the words a frame shows, nor a note left on the
   canvas in `canvas/canvas.json` sets a rule for how the product behaves, such as "the button is
   disabled until the form is valid" or "the total updates as you type": that belongs in a spec.
   Saying which state a frame shows ("the form with an error") is not a rule and passes.
4. **Usable by everyone,** as far as the frames' code states it. Where a frame sets both a text
   colour and the colour behind it, they contrast at least 4.5 to 1, or 3 to 1 for text at least
   24px, or 18.66px bold; where it sets a control's size, the control is at least 24px by 24px;
   and a control shown only as an icon has a label, such as `aria-label`, a `title` or hidden
   text. A colour or size the code doesn't state is not judged.

Beside the checks, raise under Needs a person any saved image under `canvas/assets/` that looks
like a photo of a real person or holds what looks like a customer's data, such as names, email
addresses or card numbers, since the repository may be public. Placeholder people and data, such
as "Jane Doe" or `user@example.com`, are fine.
