---
type: regex
target: trace
pattern: '"role":"assistant","content":\[\{"type":"text","text":"[^"]*\d\.\d (?:[✱✓○] )?Build review'
weight: 1
---
As the reviews ran, the build printed a numbered sub-step line for the Build review, such as "4.1 Build review".
