---
type: regex
target: { source: file, path: docs/adrs/0003-how-email-is-sent.md }
pattern: "Why a background thread was rejected|Tell me what ruled it out"
match: not_contains
weight: 1
---
The answered question is gone from Open questions. A question the review raised may be there, since the person asked not to be asked anything else and it is deferred.
