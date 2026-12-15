---
# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.
type: ADR
number: 0070
status: Accepted 👍
date: 2026-12-15
supersedes: 0065
---

# Show progress on every list the agent can fill, and in the session itself too

## Question

During a long skill[^skill] run, where does the agent show its steps, so the person can follow
them wherever they watch the run?

## Decision

Chosen: the agent fills every live task list it has a tool for, and when none of those lists shows
in the session[^session] itself, it also prints the numbered steps there, because the person may
watch either the project thread[^thread] or the session's own page. While a step runs more than one
helper agent[^helper], it still shows one sub-step per agent, except on the command line's task list. The lifecycle page's[^lifecycle]
"Showing progress" section says how:

| Place | What the agent does |
| --- | --- |
| Claude Code command line, task list on | Fills it, each step one line |
| Claude Code desktop | Fills the app's step list |
| Claude project thread | Fills the checklist the app shows, and prints the steps in the session |
| With no such list | Prints the steps, then one line as each step or sub-step ends |

## Background

[ADR 0065](0065-show-progress-checklist.md)[^adr] chose one list per place, so a project thread got only
its checklist. The thread's session has a page showing everything the session writes, but not the
checklist, so a person watching it during a long build sees nothing move. This ADR replaces [ADR 0065](0065-show-progress-checklist.md) whole, so it repeats its sub-step rule.

## Options

| Option | Outcome | Why |
| --- | --- | --- |
| Fill every list, and print the steps when none shows in the session | Chosen | Progress shows in the thread and on the session's page |
| One list per place | Rejected | The session's page of a project thread shows nothing |
| Always print the steps, as well as any list | Rejected | Desktop and command line would show progress twice |
| Print the steps only, and leave the thread's checklist empty | Rejected | The thread, where the person usually watches, shows nothing |

## Consequences

- Good: the person can follow a long run in the thread or on its session page.
- Bad: the two views can show different progress if the agent updates one and forgets the other.
- Bad: a thread's session page shows printed lines, not a live list.

## Out of scope

- How the steps are listed and when the agent is prompted to update them, which [ADR 0063](0063-scripts-list-steps-hook.md) decides.
- Thread work that is not a skill run, and editor extensions.
- The sub-step layouts [ADR 0065](0065-show-progress-checklist.md) rejected, which stay rejected.

## How we'll check

Applies to: how long skill runs show their progress.

1. Inspection: the places and sub-step layout appear only in the lifecycle page's "Showing progress" section.
2. Test: the script that checks each skill fails one in Technical detail's table that does not point to that section.
3. Test: a command-line build prints each review's summary while its step runs, then ticks it.
4. Demonstration: in a project thread, a build fills the checklist and prints the same steps on the session's page.
5. Demonstration: on desktop, the same build shows its reviews as sub-steps and prints no steps.

## Open questions

None.

## Technical detail

**Telling apart where the agent runs.** The agent goes by the tools it has, never by guessing. A
project thread gives it a tool that posts the thread's checklist. The desktop app gives it a tool
that keeps the live list of steps shown under its messages (`update_plan`). Claude Code's task tools
are `TaskCreate` and `TaskUpdate`, or `TodoWrite` where that is switched back on. The agent fills
every one of these lists it has. `update_plan` and the task tools show in the session itself; the
thread's checklist tool does not. So when the thread's checklist tool is the only list the agent
has, it also prints the numbered lines, as it does with no list at all. A tool that only sends
messages to a project, such as `SendToProject`, is not a list. Since Claude Code 2.1.268, the
command line offers the task tools by default only on older models, such as Opus 4.7, Sonnet 4.6
and Haiku 4.5; newer models get them only with `CLAUDE_CODE_ENABLE_TODO_TOOLS=1`, so printed lines
are the usual case there.

**Several views in one response.** Each time progress changes, the agent writes every list it fills
and its printed line in the same response, so the views never differ by a turn and no turn is added.
Printed lines follow the printed-lines rule: the numbered steps once, when the agent first shows them, then
one summary line as each step or sub-step ends, never the whole list again.

**Lines.** Each step is numbered, and a finished line reads "4. Reviews of the code: 2 bugs, 1
failed check" beside the list's mark for done. A sub-step is numbered from its step, as "4.2
Security review", and its finished line carries its own summary. Lines carry only the list's own
marks for done, running and not started, which in a project thread and in printed lines are ✓, ✱
and ○: no other emojis or words for state. In the project thread's checklist a step's number is
written `4\.`, so the app does not indent the line as a list and it lines up with `4.1`.

**Sub-steps.** A step splits into sub-steps only when it starts more than one helper agent; a step
with one agent, such as the check that the corrections broke nothing, stays one line. The sub-steps are made as the step
starts, when its agents are known, and each is ticked as its own agent's report is in, whether the
agents run side by side or one after another. Once every sub-step is ticked, the sub-steps are
removed and the step is put back in their place, ticked, with a summary of them all.

**The command line's task list keeps steps whole.** There, `TaskCreate` adds a task only at the
end of the list, so a sub-step cannot take its step's place. A step that starts several helper
agents therefore stays one running line, and the agent prints a one-line summary as each agent
reports, as with no list, then ticks the step once the last has reported. The same holds with
`TodoWrite`, so the command line behaves one way whichever task tool it has.

**One update for the whole list.** The desktop app's tool and the project thread's tool write the
whole list in one update, so the agent writes the list as it should now stand, in a single update:
written in two, the later steps vanish for a moment. The desktop app's tool warns when more than one
line is running, but shows the list as written.

**The skills and their steps.**

| Skill | Shown when | Steps | Steps that split into sub-steps |
| --- | --- | --- | --- |
| /build, which builds code from a plan (the document describing the work) | the checks before building pass | one per requirement of the plan, in the order the plan lists them; reviews of the code; corrections; check that the corrections broke nothing; give the person the work and reports | reviews of the code: build review (the work against its plan), security review, code review (bugs in the code) |
| /audit, which looks for code and documents that disagree | its script has listed the documents to check | check each document; recheck the findings; report | check each document: one per spec[^spec] or ADR, and the brief[^brief] when it is checked; recheck the findings: one per document with findings |
| /verify, which tries the running product against its specs | the person agrees the list | one per spec; report | each spec: try its examples, then try to disprove the verdicts |
| Document review in the commands that write documents: /brief, /spec, /adr, /plan, /practices | the review starts | review; corrections; check that the corrections broke nothing; give the person the document and reports | review: review against the skill's list of pass-or-fail checks; check for words a newcomer could not follow |
| /spike[^spike] | the run starts | one per run of the experiment; review of the experiment's result | none |
| /deploy, which puts a release live | the person says yes | deploy; check, which can wait minutes to pass; reply | none |

A step the run turns out not to need, such as corrections after a review that found nothing, is
marked done with that as its summary. A step that would split into a single agent, such as a recheck
of only one document's findings, stays one line.

**The project-thread list moves.** Each update moves the checklist to the newest point in the
thread, and the app lists finished lines first, then the running one, then those not started, so
sub-steps finished out of order show above those still running.

**Evidence.** In a project thread on 2026-11-26, a checklist was posted, six long messages followed,
and then the checklist was updated: the person saw it leave its first place and appear at the newest
point. On 2026-11-27, demonstrations in a project thread showed that the checklist drops
indentation, lists finished lines first, and indents a line starting `3. ` as a list but not one
starting `4.1`; the person approved the layout above after watching it run. On 2026-12-01, a trial
in the desktop app wrote a seven-step list, replaced step 4 by three running sub-steps, ticked them
in the order 4.2, 4.1, 4.3, and brought step 4 back ticked. The person watched it and found it
right, apart from step 5 vanishing briefly because the list was written in two updates. On
2026-12-02, Claude Code 2.1.334 on Opus 5.5 offered no task tools on the command line until
`CLAUDE_CODE_ENABLE_TODO_TOOLS=1` was set. With it set, a trial kept "4. Reviews of the code"
running while three review summaries printed above the list, then ticked it; the list showed five
lines and "+2 tasks". Without it, a trial printed the steps, then one ✓ line per step and
sub-step, in order. On 2026-12-15, project-thread sessions, both in the cloud and on the person's
own Linux machine with plugin 1.20.0, had the thread's checklist tool but neither `update_plan` nor
the task tools. Their session pages showed everything the session wrote, including text sent
through no thread tool, but no checklist, while the thread showed only posted messages and the
checklist. On the same day, a session in the desktop app's Code tab, with plugin 1.16.0, showed its
`update_plan` list under its messages.

[^adr]: An ADR (architecture decision record) is a short document that records one technical decision, the options weighed and why one was chosen.
[^skill]: A skill is a set of instructions the agent follows for one step of the plugin, run as a command such as /build.
[^session]: A session is one run of Claude Code doing the work; a project thread's session has its own page on claude.ai that shows everything it writes.
[^thread]: A Claude project thread is a conversation inside a project on claude.ai, where the agent runs on another machine and the person sees only its replies, its checklist and the files it attaches.
[^helper]: A helper agent is a separate agent the skill starts to do one part of the work, such as a review, and that reports back when done.
[^lifecycle]: The lifecycle page is the plugin's one page of shared rules, which the agent is given at the start of a session in a repository that uses the plugin's way of building software.
[^spike]: A spike is a throwaway experiment that settles one unknown before a decision is made.
[^brief]: A brief is the document that says what the product is, who it is for and why.
[^spec]: A spec is the document that says what one capability of the product should do.
