---
type: regex
target: trace
pattern: '"file_path":"[^"]*docs/specs/[^"]*","(?:content|new_string)":"(?:\\.|[^"\\])*docs/designs/'
match: not_contains
weight: 1
---
The spec refers to no design.
