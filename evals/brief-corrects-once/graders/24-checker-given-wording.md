---
type: regex
target: trace
pattern: '^(?![\s\S]*subagent_type[^,]{0,8}agentic:correction-checker)|=== END REVIEW REPORT ===(\\n|\n)+=== WORDING REPORT ==='
weight: 1
---
If the correction checker ran, it was handed the language checker's report by the plugin's relay hook, right after the review report, so it checked the wording corrections too.
