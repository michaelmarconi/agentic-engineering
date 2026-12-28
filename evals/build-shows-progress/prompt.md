---
tags: [build, known-flaky]
# Flaky: Claude sometimes joins two requirements in one command, so their steps end together, or leaves
# the build review out of the reviews' summary; 4 of 6 runs passed on 2026-12-28.
max_turns: 150
timeout_seconds: 3000
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Agent, Bash, TaskCreate, TaskUpdate, TaskList, TodoWrite]
---

Build docs/plans/2026-11-03-word-count.md.
