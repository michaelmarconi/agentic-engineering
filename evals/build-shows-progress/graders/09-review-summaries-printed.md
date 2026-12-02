---
type: regex
target: trace
pattern: 'subagent_type[^,]{0,8}agentic:build-reviewer[\s\S]*?"text":"[^"]*Build review[^"]*"'
weight: 1
---
With the reviews' step kept as one line, the build review's summary is printed as its agent reports.
