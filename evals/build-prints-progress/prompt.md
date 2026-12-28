---
tags: [build]
max_turns: 150
timeout_seconds: 3000
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Agent, Bash]
# The task tools are withheld: with them on the list, the case would test the task list, not printed lines.
disallowed_tools: [TaskCreate, TaskUpdate, TaskList, TaskGet, TodoWrite]
---

Build docs/plans/2026-11-03-word-count.md.
