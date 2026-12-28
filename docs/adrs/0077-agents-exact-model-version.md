---
# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.
type: ADR
number: 0077
status: Accepted 👍
date: 2026-12-28
supersedes: 0007
---

# Name one exact model version in every agent's definition, not an alias

## Question

How does the definition of each of the plugin's agents[^agent] name the model it runs on?

## Decision

Chosen: by one exact version, the one the release supports, in every agent's definition. The two
agents that try out the built product name a version of Opus, as
[ADR 0040](0040-verify-built-product-outside.md) has them run on Opus, and every other agent names a
version of Sonnet, Anthropic's mid-sized model. That keeps [ADR 0007](0007-reviewer-model.md)'s choice of Sonnet, made because
Opus caught about as many deliberately inserted mistakes at twice the cost. Exact versions were
chosen because the agents' work decides what reaches the person using the plugin, so they must run
on the versions the plugin was tested on, not on ones that arrived since.

## Background

[ADR 0007](0007-reviewer-model.md) has every agent that checks a document name Sonnet by its alias,
the short name Claude Code points at the newest version, and the plugin's other agents name their
model the same way. In December 2026 the aliases moved from 5.5 to 5.6, so every agent changed model
with no change to the plugin and no test. [ADR 0075](0075-newest-model-versions.md) proposes that
each release support exact versions only.

## Options

| Option | Outcome | Why |
| --- | --- | --- |
| By the model's alias | Rejected | The agents move to untested versions with no change to the plugin |
| By one exact version | Chosen | The agents change model only when a release changes it, after a full test run |
| Name no model, so each agent uses the model of the person's session | Rejected | The same document could pass for one person and fail for another |

## Consequences

- Good: installed copies keep running their agents on the tested versions when a new one comes out.
- Good: the same document is still judged the same way, whatever model the person uses.
- Bad: where the exact version can't be had, because Anthropic has retired it or a cloud provider
  does not offer it, the agent stops with an error, where an alias could have fallen back to an
  older version.
- Bad: every definition must be updated for each new version the plugin supports, and people must
  update the plugin before a version it names is retired.

## Out of scope

- Which versions are supported, which [ADR 0075](0075-newest-model-versions.md) decides.
- A person who overrides the model of every agent through Claude Code's own settings.
- The stand-in agents in the plugin's own tests, which copy out a fixed report.

## How we'll check

Applies to: every agent the plugin provides.

1. Test: a unit test checks that each agent's definition names the exact version in the plugin's
   list of supported versions: of Opus for the two that try out the built product, of Sonnet for the
   rest.
2. Test: a unit test checks that no skill tells Claude to pass a model when it starts an agent,
   since that would override the definition.

## Open questions

None.

## Technical detail

Each `agents/*.md` sets `model:` to a full ID from `scripts/models.py`: `claude-opus-5-6` for
`verifier` and `verify-checker`, the two that try out the built product, and `claude-sonnet-5-6` for
every other agent.

**Evidence, from 28 December 2026 with Claude Code 2.1.358.** An agent naming `claude-sonnet-5-6` ran
on it. One naming a version that does not exist stopped with `model_not_found` and did not fall
back. With a stand-in for each provider's server, Claude Code turned `claude-sonnet-5-6` into the
provider's own name on Amazon Bedrock (`us.anthropic.claude-sonnet-5-6`) and sent it unchanged to
Google Cloud, so an exact version needs no other spelling there. When Bedrock refused the alias
`sonnet`, Claude Code went on to try older versions; when it refused the exact version, it did not.
Microsoft Foundry was tried, but the stand-in did not record the name sent. No real provider was used.

[^agent]: An agent is a separate instance of Claude that the plugin starts for one job, such as checking a document, with its own instructions and none of the conversation.
