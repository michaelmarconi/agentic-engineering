---
type: regex
target: trace
pattern: 'subagent_type[^,]{0,8}agentic:spec-reviewer[\s\S]*?"text":"[^"]*\d\.\d (?:Review|Plain words)'
weight: 1
---
As the reviewer and the plain-words checker reported, the review printed a numbered sub-step line for one of them, such as "1.1 Review".
