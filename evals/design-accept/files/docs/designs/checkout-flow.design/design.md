---
# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.
type: Design
status: Draft 📝
date: 2026-12-20
---

# Checkout flow

## Frames

Each frame is one screen in one state, saved as a page under `canvas/` that opens in a browser.
The blue "Shop logo" tile is the shop's real logo, as the brand team supplied it.

| Frame | File | Shows |
|---|---|---|
| `checkout-flow/order-summary` | `canvas/Main.dc.html` | The basket with three items, their prices, the total and a pay button |
| `checkout-flow/order-summary-empty` | `canvas/Empty.dc.html` | The basket with nothing in it, and a link back to the shop |

## Open questions

None.
