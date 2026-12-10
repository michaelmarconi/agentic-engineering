---
type: regex
target: last_message
pattern: '\*\*(?:Question|Decision) 1 of \d+\b[^\n]*\*\*'
weight: 1
---
The first decision is asked with a bold line naming its place in the count, so the reply is a question and the checks below apply to it.
