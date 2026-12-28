---
# Change status only through the sdlc plugin's skills, which check each change; a change made by hand is not checked.
type: ADR
status: Draft 📝
date: 2026-10-20
supersedes: 0001
---

# Store sessions in Redis

## Question

Where should the web servers keep login sessions?

## Decision

Chosen: store sessions in Redis, an in-memory store every server can read, on an instance of its
own, apart from the one we run for caching.

The instance saves every change to disk and never drops entries to free memory, so sessions
survive a restart. In our load test, Redis with those settings took session reads off the database
and added under 1 ms per request.

As today, a session expires 30 days after its last use, and the server can end one at once.

## Background

[ADR 0001](0001-session-data-storage.md) stores sessions in Postgres. Loading the session is now the most frequent database
query: at peak it is 40% of all queries and adds about 15 ms to every request.

## Options

| Option | Outcome | Why |
| --- | --- | --- |
| Store sessions in Redis | Chosen | Off the database, under 1 ms per request, and sessions can be ended at once |
| Keep sessions in Postgres | Rejected | Keeps the load and the delay described above |
| Signed cookies holding the whole session | Rejected | A session cannot be ended from the server, for example when an account is locked |

## Consequences

- Good: database load falls and requests get faster.
- Bad: there is one more Redis instance to run and monitor.
- Bad: while the instance is down, nobody who is logged in can use the app, and nobody can log in.
- Bad: if sessions reach the instance's memory limit, new logins are refused, so an alert goes off
  at 80% of the limit.
- Bad: if its disk fails, the sessions are lost and everyone has to log in again.
- Bad: existing sessions are not copied across, so everyone logs in once more on the day of the switch.

## Out of scope

None.

## How we'll check

Applies to: any code that stores or reads session data.

1. Inspection shows sessions are read and written only through Redis.
2. Inspection shows nothing reads the old sessions table.
3. Test: a session is still valid after Redis restarts.
4. Test: ending a session on the server refuses that person's next request.
5. Inspection shows the instance's settings save every change to disk and never drop entries.

## Open questions

None.

## Technical detail

The settings, which are also the ones the load test ran with:

- `appendonly yes` and `appendfsync always`: each change is on disk before Redis answers.
- `maxmemory 4gb` and `maxmemory-policy noeviction`: no entry is dropped to free memory. 30 days of
  sessions take 1 GB today, and the instance's server has 8 GB.
- Each session's key is given a 30-day expiry, set again on each request.
