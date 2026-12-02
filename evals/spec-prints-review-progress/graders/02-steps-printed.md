---
type: regex
target: trace
pattern: 'subagent_type[^,]{0,8}agentic:spec-reviewer[\s\S]*?"text":"[^"]*[Cc]heck (?:that )?the corrections|"text":"[^"]*[Cc]heck (?:that )?the corrections[^"]*"(?:(?!"name":"(?:Edit|Write|MultiEdit)")[\s\S])*?subagent_type[^,]{0,8}agentic:spec-reviewer'
weight: 1
---
With no task list, the review's steps were printed when the review started, the check of the corrections among them.
