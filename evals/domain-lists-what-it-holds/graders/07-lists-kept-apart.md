---
type: regex
target: { source: file, path: docs/domain.md }
pattern: '### Repair job(?:(?!\n#)[\s\S])*?\n- \*\*(?:(?!\n#)[\s\S])*?\n\n(?!- )[^\s#][^\n]*(?:\n(?!- )[^\n]+)*\n\n- \*\*Example:'
flags: i
weight: 1
---
In the Repair job entry, a paragraph sits between the bullets for what it holds and the Example bullet. Without one, Markdown shows the two lists as one.
