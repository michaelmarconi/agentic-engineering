---
# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.
type: ADR
number: 0074
status: Draft 📝
date: 2026-12-21
supersedes: 0004
---

# Point Claude to the lifecycle page at the start of each session, only in repositories that use it

## Question

How should Claude be given the lifecycle page[^lifecycle] at the start of a session, now that the
coding tool cuts long start-of-session messages short?

## Decision

Chosen: at the start of a session, the hook[^hook] gives Claude a short message instead of the
page itself. The message says that the project uses the lifecycle, gives the page's full path,
and asks Claude to read the whole page before its first reply and before it starts any of the
plugin's commands. As before, it does this only when the repository has a brief, a domain model
or a spec with a lifecycle status, and says nothing in any other repository. A message this
short always arrives whole, and Claude reads the full page with the same tool it uses for any
other file.

## Background

[ADR 0004](0004-lifecycle-at-session-start.md) had the hook give Claude the whole lifecycle page.
Claude Code now cuts any message a hook gives over 10,000 characters down to its first 2,000
characters, saves the rest to a file and gives Claude that file's path. Nothing asks Claude to
read the file. The lifecycle page is about 38,000 characters, so Claude sees it only as far as
its "How it works" heading. In the plugin's test runs in December 2026, Claude followed rules
from later on the page, such as how a review ends, only when it happened to open the page itself.
The plugin's commands point to sections of the page rather than repeating them, so every command
depends on Claude having all of it. In a trial session given the short message this ADR chooses,
Claude read the whole page before its first reply.

## Options

| Option | Outcome | Why |
| --- | --- | --- |
| Keep giving the whole page | Rejected | It arrives cut to 2,000 characters, and Claude seldom opens the rest |
| Split the page into several messages, each under the limit | Rejected | The limit counts the whole of one hook's output, so the page would need several hooks, and the split would break again each time the page grows |
| Give a short message that asks Claude to read the page | Chosen | The message always arrives whole, however long the page grows, and Claude reads the page as it reads any file |
| Have each command read the page when it starts | Rejected | Claude would still lack the page in a session where no command runs, which [ADR 0004](0004-lifecycle-at-session-start.md) set out to avoid |

## Consequences

- Good: Claude has the whole page in every session that uses the lifecycle, however long the page
  grows.
- Good: other projects on the same computer are still unaffected.
- Bad: Claude spends one file read at the start of each such session, and may skip it; the
  plugin's test runs show whether it does.
- Bad: no experiment was run before choosing this; the choice rests on a trial session and the
  plugin's test runs, in each of which Claude read the page, and those runs will show if it stops.
- Bad: as before, a project's first sessions, before it has a brief, a domain model or a spec, do
  not get the page.
- Bad: as before, every change to the page changes what Claude is told in every project that uses
  it.

## Out of scope

- What the lifecycle page says, which the page itself holds.
- Other hooks' messages, which are already short.

## How we'll check

Applies to: what Claude is given at the start of a session in a project that uses the plugin.

1. Test: unit tests run the hook on sample projects and check that it gives a message naming the
   page's full path, shorter than 2,000 characters, when a brief, a domain model or a spec with a
   lifecycle status is present, and nothing otherwise.
2. Test: the plugin's test runs pass for cases whose outcome depends on a rule from the later part
   of the page, such as how a review ends or how progress is shown.

## Open questions

None.

## Technical detail

`scripts/session_map.py` runs as the plugin's SessionStart hook. It keeps its check for whether
the project uses the lifecycle, and its warning on Python 3.6, and returns as `additionalContext`
a fixed message holding the resolved path of `docs/lifecycle.md` in the plugin's folder. The
plugin's read hook, `scripts/own_files.py`, already lets Claude read files there without asking
the person.

[^lifecycle]: The lifecycle is the plugin's step-by-step way of building software. The lifecycle page, `docs/lifecycle.md`, describes it in one place: its documents, the commands that write them and the rules they share.
[^hook]: A hook is a script the coding tool runs automatically at set moments, here at the start of a session.
