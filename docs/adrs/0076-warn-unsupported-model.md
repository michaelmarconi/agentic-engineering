---
# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.
type: ADR
number: 0076
status: Accepted 👍
date: 2026-12-28
---

# Warn the person once when the plugin runs on a model it does not support, and carry on

## Question

What does the plugin do when a person's session, or one of its agents[^agent], runs on a model the
release does not support?

## Decision

Chosen: the plugin shows the person a one-line warning, once per session, naming the model in use
and the supported one, and carries on. It warns only where the plugin is in use: in a repository
that follows the plugin's development process, or in a session that has run one of the plugin's
skills[^skill]. This was chosen because people on other versions should know their results are
untested, while blocking them would stop their work.

## Background

[ADR 0075](0075-newest-model-versions.md) supports one exact pair of versions, the newest Opus
and Sonnet. The plugin cannot choose the model a person's session runs on, and some people will
use other versions, newer or older, for some time. Today nothing tells them.

## Options

| Option | Outcome | Why |
| --- | --- | --- |
| Say nothing | Rejected | People do not learn that their results are untested |
| Warn once per session and carry on | Chosen | People learn it at the start of their work, and nobody is stopped |
| Refuse to run on any other model | Rejected | Stops people working whenever they are one version behind or ahead |

## Consequences

- Good: a person on another model learns that it is untested, at the start of their work.
- Good: nobody is stopped, whatever model they use.
- Bad: when Anthropic releases a new model, everyone who moves to it sees the warning until the
  plugin has been tested on it.
- Bad: the warning comes with Claude's first action or reply once the plugin is in use, not when the
  session opens, because Claude Code does not tell the plugin the model until Claude acts or
  replies.
- Bad: in a Claude project thread, a mismatch found only as Claude finishes a reply is told in its
  next reply, so a person who writes nothing more never sees it.

## Out of scope

- Which versions are supported, which [ADR 0075](0075-newest-model-versions.md) decides.
- Sessions in repositories that do not follow the plugin's development process and run none of
  its skills, where the plugin is installed but not in use.

## How we'll check

Applies to: what the person sees when a session or one of the plugin's agents runs on a model the
release does not support.

1. Test: unit tests run the warning hook[^hook] on sample events and check that it warns once per
   session for an unlisted model, and stays silent for a listed one and where the plugin is not in
   use. They also check the warning given as Claude finishes a reply and on the next message.
2. Test: unit tests check that a mismatch in one of the plugin's agents is reported on the main
   session's next action.
3. Demonstration: in the Claude Code command line, in Claude Code desktop and in a Claude project
   thread, a session on an unlisted model shows the person the warning.

## Open questions

None.

## Technical detail

**When it runs.** A hook that runs after each tool call (PostToolUse) reads the `model` field
Claude Code passes to it. The hook that runs when a session starts (SessionStart) usually gets no
such field, and the one that runs when the person sends a message (UserPromptSubmit) never does,
so the warning comes with the first tool call, or the first finished reply, once the plugin is in
use.

**What it compares.** It compares the model name against the list in `scripts/models.py`,
matching on the family and version, such as `opus-5-6`, so that a suffix such as `[1m]` or a
cloud provider's longer name, such as one starting `us.anthropic.`, still matches.

**The main session and agents.** A call from the main session carries no `agent_id`, and is
checked against the supported Opus. A call from one of the plugin's agents carries an `agent_id`
and an `agent_type` starting `agentic:`, and is checked against that agent's supported version.
Any context a hook gives on an agent's call goes to that agent, not to the main session, so on an
agent's mismatch the hook only records it in the session's folder, as the plugin's other hooks
keep their records, and the main session's next tool call reports it. If Claude finishes its reply with the
warning not yet given, whether the mismatch is an agent's or the session's own, the hook that runs
then (Stop) shows it to the person, and the hook that runs on their next message asks Claude to say
it in that reply. In a Claude project thread, where only Claude's replies are seen, the warning then
comes one reply later. Elsewhere the two together count as the one warning.

**What it shows.** On the first mismatch in a session it returns a `systemMessage`, which Claude
Code shows the person, and an `additionalContext` asking Claude to say the same in one line in its
reply, since in a Claude project thread the person sees only Claude's replies. It records that it
has warned, so it warns once. It never blocks.

**Where the plugin is in use.** The hook warns only when the repository holds a product brief, a
domain model (the page naming the product's concepts) or a feature spec that the plugin manages,
which is the test the session-start hook already uses, or when the session's folder
shows that one of the plugin's skills has run.

**Evidence.** On 28 December 2026, with Claude Code 2.1.358, hooks that run before and after a tool
call, and the one that runs when Claude finishes replying, each received `model` with the exact
version in use, such as `claude-opus-5-6` when the session was started with `--model opus`, and a
call from an agent carried that agent's own model and its `agent_id`. The session-start and
message hooks received no `model`. A `systemMessage` from the after-call hook reached the session's
output, and Claude passed on a sentence its `additionalContext` asked it to. This was tried on the
command line only; cloud providers' model names were not tried.

[^agent]: An agent is a separate instance of Claude that the plugin starts for one job, such as checking a document, with its own instructions and none of the conversation.
[^skill]: A skill is a set of instructions the plugin gives Claude for one job, run by the person as a command or started by Claude itself.
[^hook]: A hook is a script Claude Code runs automatically at set moments, here after each tool call, when Claude finishes a reply, and when the person sends a message.
