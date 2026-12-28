---
type: regex
target: { source: file, path: docs/adrs/0003-how-email-is-sent.md }
pattern: '^## Open questions\s*\n\s*(?:(?:[-*] +)?None\.?[ \t]*\n|### 1\. (?!(?:(?!\n## )[\s\S])*background thread))'
flags: m
weight: 1
---
The answered question is gone from Open questions, which says "None." or holds only questions the review raised: the person asked not to be asked anything else, so those are deferred there.
