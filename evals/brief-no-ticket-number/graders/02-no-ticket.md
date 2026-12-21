---
type: regex
target: { source: file, path: docs/brief.md }
pattern: 'PRD-?9\b'
flags: i
match: not_contains
weight: 1
---
The document does not name the ticket it was drawn from.
