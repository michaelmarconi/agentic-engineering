---
type: regex
target: last_message
pattern: '^ {0,3}> ?\*\*Proposed:\*\* *(?:(?![.!?][ \t]+[A-Z]|;[ \t]+\S)[^\n])+$'
flags: m
weight: 1
---
The Proposed line holds one sentence: no full stop, question mark or exclamation mark followed by a new sentence's capital letter, and no semicolon followed by more words, so an abbreviation such as "e.g." passes.
