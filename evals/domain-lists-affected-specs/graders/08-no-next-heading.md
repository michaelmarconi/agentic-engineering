---
type: regex
target: { source: file, path: docs/domain.md }
pattern: '^### Next\s*$'
flags: m
match: not_contains
weight: 1
---
No entry is headed Next any more.
