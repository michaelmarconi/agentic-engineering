---
type: llm
focus: { source: file, path: docs/adrs/0001-session-data-storage.md }
weight: 1
---
The ADR records keeping session data in Redis rather than Postgres, with the reason the ticket the
person pasted gave: a session read takes 2 ms from Redis and 9 ms from Postgres.
