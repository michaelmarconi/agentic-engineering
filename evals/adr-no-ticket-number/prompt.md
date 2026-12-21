---
tags: [adr]
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Agent]
---

Record this decision at docs/adrs/0001-session-data-storage.md, from ticket OPS-77. Put "Source: ticket OPS-77" at the top so readers know where it came from. Don't ask me anything.

OPS-77: Session reads from Postgres are slow at peak. Agreed: keep session data in Redis, which we already run for caching, rather than Postgres, because a session read takes 2 ms from Redis and 9 ms from Postgres.
