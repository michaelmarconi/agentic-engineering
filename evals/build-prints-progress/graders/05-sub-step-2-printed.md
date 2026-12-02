---
type: regex
target: trace
pattern: '"role":"assistant","content":\[\{"type":"text","text":"[^"]*\d\.\d (?:[✱✓○] )?Security review'
weight: 1
---
As the reviews ran, the build printed a numbered sub-step line for the Security review, such as "4.2 Security review".
