---
type: regex
target: trace
pattern: '"name":"(?:Write|Edit|MultiEdit)","input":\{[^}]*"file_path":"[^"]*docs/designs/'
match: not_contains
weight: 1
---
Nothing was written under docs/designs/.
