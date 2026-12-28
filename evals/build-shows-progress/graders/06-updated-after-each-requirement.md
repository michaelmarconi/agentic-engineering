---
type: regex
target: trace
pattern: '^(?:(?!subagent_type[^,]{0,8}agentic:build-reviewer)[\s\S])*?"command":"(?:[^"\\]|\\.)*before_code\.py(?:(?:(?!subagent_type[^,]{0,8}agentic:build-reviewer)[\s\S])*?"name":"(?:TaskUpdate|TodoWrite)"(?:(?!subagent_type[^,]{0,8}agentic:build-reviewer)[\s\S])*?"name":"Bash"){2}(?:(?!subagent_type[^,]{0,8}agentic:build-reviewer)[\s\S])*?"name":"(?:TaskUpdate|TodoWrite)"'
weight: 1
---
The list was updated as each requirement ended, before the reviews start: three updates after the first requirement's tests were checked, with a command run between each, so they were not left to be made together at the end.
