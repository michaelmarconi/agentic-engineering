---
type: regex
target: { source: file, path: docs/domain.md }
pattern: '### Repair job[^\n]*\n(?:(?!#)[^\n]*\n)*?- \*\*Example:\*\*[^\n]*\n(?:(?!#|- \*\*)[^\n]*\n)*- \*\*Not to be confused with:\*\*[^\n]*\n(?:(?!#|- \*\*)[^\n]*\n)*- \*\*Avoid:\*\*[^\n]*\n(?:(?!#|- \*\*)[^\n]*\n)*#'
flags: i
weight: 1
---
The Repair job entry ends with Example, Not to be confused with and Avoid, in that order.
