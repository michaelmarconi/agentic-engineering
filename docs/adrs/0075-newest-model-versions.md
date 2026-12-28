---
# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.
type: ADR
number: 0075
status: Accepted 👍
date: 2026-12-28
supersedes: 0017
---

# Support only the newest exact versions of Opus and Sonnet

## Question

Which versions of Anthropic's models does each release of the plugin support?

## Decision

Chosen: each release supports one exact pair of model versions: the newest Opus, for the person's
session and for the plugin's agents[^agent] that run on Opus, and the newest Sonnet, for the
agents that run on Sonnet, which include every reviewer[^reviewer]. A pair is claimed only once a
full test run[^eval] on exactly that pair has every case passing, and every later change merges
only when the tests of the skills[^skill] it affects pass on that pair. This was chosen because a
promise is only as good as the versions it was tested on, and testing one pair keeps the cost to
one run per change.

## Background

[ADR 0017](0017-supported-ai-models.md) supports and tests the plugin on Opus only, and
[ADR 0007](0007-reviewer-model.md) runs every reviewer on Sonnet. Both name a model by its alias,
the short name such as "opus" that Claude Code points at Anthropic's newest version. In December
2026 Claude Code moved both aliases from version 5.5 to 5.6. The plugin's last full test run, a
week earlier, ran on 5.5, so people on an up-to-date Claude Code now use a pair of versions nobody
has tested. Some people will also stay on older versions, through an older Claude Code or a cloud
provider that offers new versions later than Anthropic does.

## Options

| Option | Outcome | Why |
| --- | --- | --- |
| Keep supporting "Opus" by alias, untied to a version | Rejected | The promise silently moves to versions nobody has tested |
| Support the newest pair only | Chosen | One full test run per new model, and one test run per change |
| Support the newest pair and the one before it | Rejected | Doubles the cost of testing every change, for people who can mostly update |

## Consequences

- Good: the README's promise names the exact versions the tests passed on.
- Good: while a pair is the newest, each change costs one test run of the skills it affects.
- Bad: every new Opus or Sonnet needs a full test run, about $300 at present, before the plugin
  can claim it.
- Bad: a person on an older version uses a pair the current release was never tested on.
- Bad: the plugin cannot choose the model a person's session runs on, since Claude Code keeps the
  session's own model whenever Claude starts a skill itself, so nothing guarantees the skills run
  on the supported Opus.

## Out of scope

- What the plugin does when a session or agent runs on another model, which
  [ADR 0076](0076-warn-unsupported-model.md) decides.
- How each agent names its model, by alias or by exact version, which
  [ADR 0077](0077-agents-exact-model-version.md) decides.
- The effort level[^effort] a session runs at: the tests use each model's default.
- Haiku, Anthropic's smallest model, which runs only the stand-in agents of the plugin's own tests.

## How we'll check

Applies to: which models the plugin claims to support, and the models its tests run on.

1. Inspection: the README names the exact supported versions, and they match the plugin's single
   list of them.
2. Test: unit tests check that the commands for the test runs in this repository's rules name the
   same exact versions as that list.
3. Inspection: before a change to the list merges, the results of a full test run on the new pair
   show every case passing.
4. Inspection: before any other change merges, the test cases of every skill it affects pass on
   the listed pair.

## Open questions

None.

## Technical detail

**What a change affects.** A change affects a skill when it alters the skill itself, any agent the
skill starts, any hook or script it relies on, or anything they read.

**The list.** `scripts/models.py` holds the supported exact versions, at present
`claude-opus-5-6` for the session and the Opus agents (the verifier and its checker), and
`claude-sonnet-5-6` for the Sonnet agents and for the model that grades the test runs. Changing
the supported pair means changing this list, running the full test suite on the new pair, and
updating the README in the same change.

**Passing.** A case that fails through the model's own judgement still counts as passing when it
carries the `known-flaky` tag, or when it passes on one rerun and is then given that tag and a note
saying why, as the rules in `AGENTS.md` have it.

**The test runs.** The eval commands in `AGENTS.md` and the usage text of
`scripts/failed_check_evals.py` pass `--model claude-opus-5-6 --judge-model claude-sonnet-5-6`
instead of the aliases. A unit test reads both and fails when they differ from the list.

**Evidence.** The records of the full test run on 21 December 2026 show it ran on
`claude-opus-5-5` and `claude-sonnet-5-5`. [Claude Code's page on skills](https://code.claude.com/docs/en/skills) says a skill's own model
setting applies only for the turn in which the person types its command, and that when Claude
runs the skill, the session keeps its model.

[^agent]: An agent is a separate instance of Claude that the plugin starts for one job, such as checking a document, with its own instructions and none of the conversation.
[^reviewer]: A reviewer is an agent that checks a document the plugin wrote before the person sees it.
[^eval]: A test run, or eval run, runs Claude with the plugin on sample conversations and grades what it did.
[^skill]: A skill is a set of instructions the plugin gives Claude for one job, run by the person as a command or started by Claude itself.
[^effort]: The effort level is a Claude setting for how much the model reasons before it answers.
