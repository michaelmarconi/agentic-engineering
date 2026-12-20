# Building against a design

A plan's Designs section names frames of designs: each frame one screen in one state, saved under
`docs/designs/<subject>.design/canvas/`. Each frame is a step of its own in the list steps.py
prints, after the requirements.

For each frame:

1. Find its file: the File its design's Frames table gives, under the design's folder.
2. Open it. Where the practices name a browser, or the session has one, open the file in it and
   look at the screen; otherwise read its HTML and styles. It needs no network.
3. Make the product's screen look like it, using the product's own code and components, never by
   copying the frame's HTML, which is written for the canvas.
4. Commit.

A design is guidance, not a promise: nothing checks the product against it. Test only what a
spec asks for, and where the frame and a spec or ADR disagree, follow the spec or ADR and note the
difference for the report. Never edit the design: a plugin hook refuses any change under
`canvas/`.
