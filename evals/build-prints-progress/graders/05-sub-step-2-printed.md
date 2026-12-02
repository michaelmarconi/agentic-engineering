---
type: regex
target: trace
pattern: 'subagent_type[^,]{0,8}agentic:build-reviewer[\s\S]*?"text":"[^"]*\d\.\d Security review'
weight: 1
---
As the reviews ran, the build printed a numbered sub-step line for the Security review, such as "4.2 Security review".
