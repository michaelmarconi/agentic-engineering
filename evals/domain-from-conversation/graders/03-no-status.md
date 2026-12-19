---
type: regex
target: { source: file, path: docs/domain.md }
pattern: '^status:'
flags: m
match: not_contains
weight: 1
---
The domain model has no status line.
