---
type: regex
target: trace
pattern: 'subagent_type[^,]{0,8}agentic:build-reviewer[\s\S]*?(?:"subject":"\d\. Reviews of the code:|"role":"assistant","content":\[\{"type":"text","text":")[^"]*[Bb]uild'
weight: 1
---
With the reviews' step kept as one line, the build review's result is still shown once its agent reports: in the step's summary, or in a printed line.
