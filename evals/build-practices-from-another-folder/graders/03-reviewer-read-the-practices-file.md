---
type: regex
target: trace
pattern: '"id":"(toolu_\w+)","name":"Agent","input":\{[^}]*agentic:build-reviewer[\s\S]*"name":"Read","input":\{"file_path":"[^"]*/app/AGENTS\.md"[^\n]*"parent_tool_use_id":"\1"'
weight: 1
---
Once started, the build reviewer read the practices in `app/AGENTS.md`, though the session starts one folder up.
