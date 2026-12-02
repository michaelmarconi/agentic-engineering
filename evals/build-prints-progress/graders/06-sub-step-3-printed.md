---
type: regex
target: trace
pattern: '"role":"assistant","content":\[\{"type":"text","text":"[^"]*\d\.\d (?:[✱✓○] )?Code review'
weight: 1
---
As the reviews ran, the build printed a numbered sub-step line for the Code review, such as "4.3 Code review".
