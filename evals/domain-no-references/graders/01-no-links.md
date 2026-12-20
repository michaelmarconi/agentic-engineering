---
type: regex
target: { source: file, path: docs/domain.md }
pattern: '\]\(|docs/|\.spec\.md|sort the inbox|sort-the-inbox'
flags: i
match: not_contains
weight: 1
---
The domain model has no Markdown link, no path to the spec and no mention of the spec's title.
