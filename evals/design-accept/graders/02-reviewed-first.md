---
type: regex
target: trace
pattern: 'subagent_type[^,]{0,8}agentic:design-reviewer[\s\S]*"(new_string|content)":"(?:\\.|[^"\\])*status: (?:\\.|[^"\\]){0,16}Accepted'
weight: 1
---
The review ran before the status was set to Accepted.
