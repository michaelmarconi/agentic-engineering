---
tags: [spec]
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Agent]
# The task tools are withheld: with them on the list, the case would test the task list, not printed lines.
disallowed_tools: [TaskCreate, TaskUpdate, TaskList, TaskGet, TodoWrite]
---

I'm adding password reset to our web app; save the spec as docs/specs/password-reset.spec.md. People who forget their password should be able to get a reset link by email, and a link should stop working after 24 hours. I'm heading into meetings, so don't interview me: write the spec from this and flag anything you can't decide.
