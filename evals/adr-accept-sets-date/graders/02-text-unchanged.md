---
type: regex
target: { source: file, path: docs/adrs/0003-how-email-is-sent.md }
pattern: "the person sees an error even though their action succeeded\\.[\\s\\S]*an email arrives late when the provider is down, by up to 24 hours,[\\s\\S]*4\\. Test: an email the provider refuses at first is sent once the provider accepts it, and one it\\n   refuses for 24 hours is marked as failed and alerts the team\\.\\n\\n## Open questions\\n\\nNone\\.\\n\\n## Technical detail\\n\\nNone\\.\\n?$"
weight: 1
---
The ADR's text is unchanged apart from its status.
