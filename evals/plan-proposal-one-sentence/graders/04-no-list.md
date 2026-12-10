---
type: regex
target: last_message
pattern: '^ {0,3}> ?\*\*Proposed:\*\*(?:(?!\*\*Why:\*\*)[\s\S])*^ {0,3}> ?(?:[-*+]|\d+[.)]) '
flags: m
match: not_contains
weight: 1
---
No bullet or numbered list sits between the Proposed line and the Why line.
