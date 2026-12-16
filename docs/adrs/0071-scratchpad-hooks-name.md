---
# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.
type: ADR
number: 0071
status: Draft 📝
date: 2026-12-16
supersedes: 0051
---

# Keep every file the plugin writes outside the repository in the scratchpad its hooks are given

## Question

Where does the plugin write the files it keeps outside the repository: the reports a build[^build],
an audit[^audit] or a verify run[^verify] ends with, and the records its hooks keep during a session?

## Decision

Chosen: the session's scratchpad[^scratchpad], for every file the plugin writes outside the
repository, taking as the scratchpad the folder Claude Code gives the plugin's hooks, so the
plugin works whatever path the folder has. The scratchpad is the one folder the person can open in
every app, and a report is read once, soon after its run.

## Background

[ADR 0051](0051-every-file-outside-scratchpad.md) chose the scratchpad, and had scripts accept only a
path ending in the session's own id, the only layout Claude Code then used. The Claude Code desktop
app now puts the scratchpad at a path with no session id in it. Scripts there refuse that
folder, so a build's report lands where the app cannot open it. This ADR replaces
[ADR 0051](0051-every-file-outside-scratchpad.md) whole, so it repeats its choice of folder.

## Options

| Option | Outcome | Why |
| --- | --- | --- |
| The scratchpad, as the hooks are given it | Chosen | One place every app can show, whatever its path |
| The scratchpad, only at a path ending in the session's id | Rejected | Scripts refuse the desktop app's scratchpad |
| The scratchpad, at any folder Claude passes | Rejected | A mistyped path would be used without question |
| A private folder in the system's temporary folder | Rejected | The desktop app cannot open it |

## Consequences

- Good: the person opens the report from the reply in the terminal, the desktop app and a project thread[^thread].
- Good: a script and the hooks always use the same folder, so a build's records and its report stay together.
- Bad: a report is gone once the scratchpad is cleared; a copy attached in a project thread stays.
- Bad: a script run before any hook has run in the session can only accept the older layout.
- Bad: untested, at the person's word: that the desktop app opens files at the new path.

## Out of scope

- Sessions with no scratchpad: they get a private folder in the system's temporary folder, as tests do today.
- How a file is shown to the person, which [ADR 0055](0055-show-file-lifecycle-page.md) decides.
- The decisions of [ADR 0034](0034-report-copied-by-script.md), [ADR 0040](0040-verify-built-product-outside.md) and [ADR 0050](0050-checker-hook-answers.md), which stand.

## How we'll check

Applies to: any code that writes or reads a file the plugin keeps outside the repository.

1. Test: a sample build, audit and verify each write their report in the given scratchpad only.
2. Test: each hook keeps its records in the scratchpad it is given.
3. Test: a script accepts a scratchpad with no session id in its path once a hook has saved that path.
4. Test: a script refuses a scratchpad path that is neither the saved one nor ends in this session's id.
5. Demonstration: in the desktop app's Code tab, a build's report opens from the reply.

## Open questions

None.

## Technical detail

**The folder.** Every hook is given the scratchpad as `scratchpad_dir` in its input, and keeps its
records under `<scratchpad>/agentic/`. Scripts that Claude runs take it as `--scratchpad <path>`.

**How a script knows the path is this session's.** Each hook, as it reads its input, saves
`scratchpad_dir` to a file named `scratchpad` in this session's own folder inside
`agentic-<user id>` in the system's temporary folder, which only that user can open, so no other
user can plant a path there. A script accepts `--scratchpad` when the path, normalised, is the one
saved for its session, or, failing that, when it ends in `/<session id>/scratchpad`, the older
layout. Otherwise it refuses and names the reason. The path must also exist.

**What lives there.** Under `<scratchpad>/agentic/`: `reports/` (build, audit and verify reports),
`reviews/`, `builds/`, `audits/`, `verifies/`, `sessions/` and the experiment step's working
folders, as [ADR 0051](0051-every-file-outside-scratchpad.md) set out.

**Evidence.** On Claude Code 2.1.328, three command-line runs with a hook logging its input found
`scratchpad_dir` on every event the plugin uses, always the path Claude itself was given, ending in
`/<session id>/scratchpad`; in one run Claude mistyped the long path once, which is why scripts
check it. On 2026-12-16, in the desktop app's Code tab, a hook logging its input at session start
and at a prompt was given `/private/tmp/claude-<user id>/s/<number>/scratchpad`, the same path
Claude named as its scratchpad, with no session id in it. A report of the same day found scripts
refusing that path at the end of a build.

[^build]: A build is the plugin's step that writes the code for one plan, tests first, and has it reviewed by separate Claude agents.
[^audit]: An audit is the plugin's step that checks whether the code still agrees with the project's accepted documents.
[^verify]: A verify run is the plugin's step that starts the built product and checks it against the accepted specs from outside.
[^scratchpad]: The scratchpad is a folder Claude Code gives each session for temporary files; Claude Code decides when it is cleared.
[^thread]: A Claude project thread is one conversation inside a project in the Claude app; a file attached to a reply there is kept with the project.
