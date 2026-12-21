---
type: regex
target: trace
pattern: 'subagent_type[^,]{0,8}agentic:spec-reviewer(?:(?!agentic:correction-checker)[\s\S])*?"role":"assistant","content":\[[^\n]*?"type":"text","text":"(?:(?:[^"\\]|\\.)*?\\n)?[^A-Za-z0-9\\"]{0,4}\d\.1 [^A-Za-z0-9\\"]{0,4}[A-Z]'
weight: 1
---
After the reviewer started and before the correction checker did, a numbered sub-step line was printed on a line of its own for the first of the review's two agents, such as "1.1 Review", rather than only named inside the step's line before the review.
