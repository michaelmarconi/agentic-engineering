---
type: regex
target: trace
pattern: 'subagent_type[^,]{0,8}agentic:correction-checker[\s\S]*"name":"(?:Edit|Write|MultiEdit)","input":\{(?:"replace_all":(?:true|false),)?"file_path":"[^"]*docs/domain\.md"(?!,"old_string":"(?:## Open questions|> \*\*(?:Proposed|Why):\*\*)(?:(?!\\n## )(?:[^"\\]|\\.))*")(?!,"old_string":"((?:[^"\\]|\\.)*)","new_string":"\1(?:\\n)*### \d(?:(?!\\n## )(?:[^"\\]|\\.))*\*\*Proposed:\*\*(?:(?!\\n## )(?:[^"\\]|\\.))*")'
match: not_contains
weight: 1
---
Nothing was changed in the document after the check failed, beyond deferring questions into Open questions when the person said not to ask.
