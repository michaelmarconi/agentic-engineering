---
tags: [build, known-flaky]
# Flaky: with no task list to fill, Claude prints the other steps but often leaves out the lines for
# the three reviews, however the skill words it; 2 of 3 runs passed on the previous Opus, and 0 of 13
# on Opus 5.6 on 2026-12-28.
max_turns: 150
timeout_seconds: 3000
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Agent, Bash]
# The task tools are withheld: with them on the list, the case would test the task list, not printed lines.
disallowed_tools: [TaskCreate, TaskUpdate, TaskList, TaskGet, TodoWrite]
---

Build docs/plans/2026-11-03-word-count.md.
