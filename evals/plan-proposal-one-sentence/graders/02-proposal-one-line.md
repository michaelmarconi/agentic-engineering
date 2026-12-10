---
type: regex
target: last_message
pattern: '^ {0,3}> ?\*\*Proposed:\*\* *\S[^\n]*\n {0,3}>[ \t]*\n {0,3}> ?\*\*Why:\*\*'
flags: m
weight: 1
---
The proposal is one line, followed straight away by a line holding only ">" and the Why line: no list of parts under it.
