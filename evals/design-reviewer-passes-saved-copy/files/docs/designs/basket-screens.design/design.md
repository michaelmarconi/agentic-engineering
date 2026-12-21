---
# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.
type: Design
status: Draft 📝
date: 2026-12-21
---

# Basket screens

## Frames

Each frame is one screen in one state, saved as a page under `canvas/` that opens in a browser.

| Frame | File | Shows |
|---|---|---|
| `basket-screens/basket-with-items` | `canvas/Main.dc.html` | The basket on a phone with two items in it, each with its name, quantity and price, then the total and a "Check out" button |
| `basket-screens/empty-basket` | `canvas/Empty.dc.html` | The basket on a phone with nothing in it: a message that it is empty and a "Browse plants" button |

## Open questions
