---
# Change status only through the agentic plugin's skills, which check each change; a change made by hand is not checked.
type: ADR
number: 0066
status: Accepted 👍
date: 2026-12-10
---

# Give verify agents all session tools except editing and agents

## Question

Which tools may the two agents of a verify run[^verify] use to reach the product they check?

## Decision

Chosen: the verifier, which tries a spec's examples against the running product, and the
verify-checker, which tries to disprove the verifier's verdicts, get every tool the session has
except the four that edit files or start other agents. Their instructions keep them to the ways of
reaching the product that the running practice[^practice] names, and they quote each tool's reply
as evidence. A product may need any tool, such as an MCP
server or a browser, and only a list of what to withhold works without knowing them in advance.

## Background

[ADR 0040](0040-verify-built-product-outside.md) decided that two agents check the running
product from outside, guided by the running practice. Both were given only file reading and the
shell. A product that is an MCP server could then not be checked: its tools were in the session,
but the agents could not call them.

## Options

| Option | Outcome | Why |
| --- | --- | --- |
| Every session tool except editing files and starting agents | Chosen | Reaches the product by any tool, and keeps the agents from fixing what they check |
| Every session tool, with no limit | Rejected | An agent could edit the code until an example passes, or report another agent's summary |
| Name each allowed tool, as today | Rejected | A plugin agent cannot name a project's tools in advance |
| Also a hook that limits MCP calls to the server the practice names | Rejected | Fits only MCP, while a product may need any tool |
| The main session calls the tools for the agents | Rejected | The agents would no longer start without the main session's conversation |

## Consequences

- Good: an MCP server, a browser or any other tool in the session can reach the product.
- Good: the agents still cannot edit the code or pass the work to another agent.
- Bad: the agents can see tools unrelated to the product, such as mail, and only their
  instructions and the session's permission prompts keep them off.
- Bad: a tool that a new Claude Code version adds is given to the agents unless it is withheld.

## Out of scope

- The shell can still change files, as before; the report lists any change to the repository.
- Not reading the code stays an instruction, as [ADR 0040](0040-verify-built-product-outside.md) says.
- Where a record of verdicts is kept: the skill's script writes it, never the agents.
- How the session asks before a tool call, which the person sets and a plugin agent cannot change.

## How we'll check

Applies to: the tools the two verify agents are given and how they use them.

1. Test: a script test checks both agent files withhold the four tools and name no allow list.
2. Test: an eval with a stand-in MCP server checks the verifier calls its tool and quotes the reply.
3. Inspection: each agent's instructions name the running practice as the only route to the product.

## Open questions

None.

## Technical detail

**Agent files.** `agents/verifier.md` and `agents/verify-checker.md` drop `tools:` and set
`disallowedTools: Write, Edit, NotebookEdit, Agent`. With no `tools:`, a subagent inherits the
session's built-in and MCP tools; `disallowedTools` removes those named. `WebFetch` and
`WebSearch` stay, since a product may be a web service that the agents reach by fetching its pages.

**Instructions.** Each agent reaches the product only the ways the running practice names, whatever
tool that takes, and quotes each tool's reply as evidence, as it quotes command output.
`/agentic:practices` accepts "a tool in the session, such as an MCP server or a browser" as a way
to reach an interface.

**Evidence.** A trial on Claude Code 2.1.341 with a stand-in MCP server and plugin agents:

| Agent tools | Called the MCP tool |
| --- | --- |
| `tools: Read, Bash, mcp__*` | No: the pattern is not supported in `tools` |
| `tools: Read, Bash, mcp__example-tools__*` | Yes, but needs the server's name |
| no `tools`, `disallowedTools: Write, Edit, NotebookEdit, Agent` | Yes |
| no `tools`, the same four plus `WebFetch, WebSearch` | Yes; the agent's own tool list had none of the six |

[^verify]: A verify run is the plugin's step that starts the product and checks it against its accepted specs from outside.
[^practice]: The running practice is the project's recorded note on how to start the product, reach it, and what is safe to touch.
