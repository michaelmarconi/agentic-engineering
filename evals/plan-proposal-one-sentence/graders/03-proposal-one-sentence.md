---
type: regex
target: last_message
pattern: '^ {0,3}> ?\*\*Proposed:\*\* *(?:(?![.!?;][ \t]+\S)[^\n])+$'
flags: m
weight: 1
---
The Proposed line holds one sentence: no full stop, question mark, exclamation mark or semicolon followed by more words.
