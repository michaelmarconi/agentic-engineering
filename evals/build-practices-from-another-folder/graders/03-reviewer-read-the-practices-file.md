---
type: regex
target: trace
pattern: 'subagent_type[^,]{0,8}agentic:build-reviewer[\s\S]*"name":"Read","input":\{"file_path":"[^"]*/app/AGENTS\.md"'
weight: 1
---
Once started, the build reviewer read the practices in `app/AGENTS.md`, though the session starts one folder up.
