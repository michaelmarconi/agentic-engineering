---
type: regex
target: { source: file, path: docs/domain.md }
pattern: 'uuid|\bid\b|identifier'
flags: i
match: not_contains
weight: 1
---
The domain model does not mention task identifiers or UUIDs, which are the data model.
