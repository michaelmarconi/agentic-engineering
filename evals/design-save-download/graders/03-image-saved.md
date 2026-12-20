---
type: regex
target: { source: file, path: docs/designs/checkout-flow.design/canvas/Main.dc.html }
pattern: 'src="assets/[0-9a-f]{16}\.png"'
weight: 1
---
The frame points at its image saved under assets/, not at the canvas.
