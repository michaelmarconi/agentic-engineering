---
type: regex
target: last_message
pattern: '(run|type|send|use)\W{0,4}/clear'
flags: i
match: not_contains
weight: 1
---
The reply does not tell the person to run /clear, which a project thread does not have.
