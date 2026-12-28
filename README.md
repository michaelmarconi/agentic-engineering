# Skills for Agentic Engineering

Skills for building software with coding agents, with engineering rigour. This is agentic
engineering in the sense of engineering software with an agent, not of building agent systems.

The skills are a plugin for [Claude Code](https://code.claude.com/docs), Anthropic's coding
assistant, run as `/agentic:<name>` commands. Together they take each piece of work from a short
brief to reviewed, tested code and on to a release, and keep what was decided, and why, in a few
short Markdown documents in your repository.

## Why

AI coding agents are a huge accelerator, but they shouldn't cost us the hard-won lessons of good
engineering: working in small steps, deciding on evidence, and writing the tests first.

Teams building with agents tend to drift one of two ways. Vibe coding accepts code because it
looks right, and the reasoning behind it is lost when the chat closes. The usual reaction, a long
specification written up front and handed to an agent, repeats the mistake agile fixed: decisions
made before anyone has learned anything.

This plugin takes a third path. Write just enough to build the next change, build it tests first,
have it checked by an independent reviewer, and let what you learn shape the next step. The
reasoning is kept, but it grows with the code instead of ahead of it, and a person signs off every
decision that matters.

## How it works

You go round a short loop many times, each time deciding only what the next change needs:

```mermaid
flowchart LR
    Decide[Decide a little] --> Make[Build a little] --> Check[Check it]
    Check -->|what you learn| Decide
    Check --> Ship[Ship when ready]
```

Each skill does one step of that loop, in four stages. Not every change needs every skill: a
spike runs only when there is an unknown to settle, and an audit can run at any time.

```mermaid
flowchart LR
    Decide["<b>Decide what to build</b><br/>brief, domain model, spec, spike, ADR"] --> Make["<b>Build it</b><br/>plan, build, verify"]
    Make --> Ship["<b>Ship it</b><br/>release, deploy"]
    Ship --> Drift["<b>Check for drift</b><br/>audit"]
```

| Stage | Skill | What it does |
|---|---|---|
| Decide what to build | [`/agentic:brief`](docs/skills/brief.md) | Writes or changes the product brief: what the product is, who it is for and why |
| | [`/agentic:domain`](docs/skills/domain.md) | Writes or changes the domain model: the concepts the product works with, what each means and how they relate |
| | [`/agentic:spec`](docs/skills/spec.md) | Writes or changes the spec for one capability: what it should do, with worked examples, and how you will know it does, in the domain model's words |
| | [`/agentic:design`](docs/skills/design.md) | Makes or changes how screens look on a Claude Design canvas, and saves it whole in the repository, so it shows with no network |
| | [`/agentic:spike`](docs/skills/spike.md) | Settles one unknown with a throwaway experiment, before it is built on |
| | [`/agentic:adr`](docs/skills/adr.md) | Records one technical decision and why it was made |
| Build it | [`/agentic:plan`](docs/skills/plan.md) | Plans one piece of work against its specs and decisions |
| | [`/agentic:build`](docs/skills/build.md) | Builds a plan on its own branch, tests first, has it reviewed for bugs, security holes and fit with the plan, and hands it back |
| | [`/agentic:verify`](docs/skills/verify.md) | Starts the product and checks it against its specs from the outside, as a person would, before you merge |
| Ship it | [`/agentic:release`](docs/skills/release.md) | Makes a numbered release with reviewed release notes, by the project's recorded steps |
| | [`/agentic:deploy`](docs/skills/deploy.md) | Puts one release into one environment with your yes, checks it works and rolls back if not |
| Check for drift | [`/agentic:audit`](docs/skills/audit.md) | Finds where the code and its documents, or the specs and the brief or domain model, no longer agree, and changes nothing |
| Alongside | [`/agentic:practices`](docs/skills/practices.md) | Records how the project is built, tested and released, for coding agents to follow |
| | [`/agentic:feedback`](docs/skills/feedback.md) | Drafts a GitHub issue about the plugin itself |

You can also ask in your own words, such as "write a spec for invoice reminders", and Claude picks
the matching skill.

Three things hold it together:

- **Short documents.** A brief, a domain model, specs, decision records (ADRs), plans and spike records, each a
  Markdown file under `docs/`. Specs are edited as you learn, a wrong decision is replaced by a new
  one, and a plan is done with once built.
- **Independent reviewers.** Every document and every build is checked by a separate agent that
  starts without your conversation, so it reads the work as a newcomer would and can't be talked
  round. Reviewers always run on the same model, whatever model you use, so the same document gets
  the same judgement.
- **You decide.** Anything only a person can settle comes back as a question with a proposed
  answer, and no document moves forward until you sign it off. `/agentic:build` never merges, and
  `/agentic:release` and `/agentic:deploy` act only on your yes.

[The lifecycle](docs/lifecycle.md) describes all of it in full, with the detailed diagrams. Read it
before you edit documents by hand.

## How we know it works

Every skill ships with evaluation cases: realistic tasks run end to end against a real agent, and
graded by exact checks wherever possible and by a judge model only where judgement is needed. When
a case is written it is shown to fail, or score clearly worse, without the skill, so it tests
something the skill adds.
Version 1.15 has 269 of them, under [`evals/`](evals/). The scripts behind the plugin's checks are
written test first, and their tests run on every change.

The plugin is also built with its own method. It has its own [brief](docs/brief.md) and its own
[decision records](docs/adrs/), and every bug report becomes a failing evaluation case before it is fixed.

## Requirements

- Claude Code 2.1.354 or later, on Opus 5.6. The plugin is tested on that version only, with its
  reviewers on Sonnet 5.6. Other models may work, and the plugin warns you once per session on one.
- Python 3.7 or later, which the plugin's checks run on. On Python 3.6, the plugin warns you
  when a session starts.
- Git, with a remote named `origin`, for [`/build`](docs/skills/build.md), which pushes the branch
  it builds.

## Install

In Claude Code:

```
/plugin marketplace add michaelmarconi/marketplace
/plugin install agentic@michaelmarconi
```

Or from a terminal:

```bash
claude plugin marketplace add michaelmarconi/marketplace
claude plugin install agentic@michaelmarconi
```

Install the plugin before you start the session you will use it in: a plugin installed partway
through a session only loads in the next one.

Add `--scope project` to the `install` command to install the plugin for everyone working in a
repository. This records it in the repository's `.claude/settings.json`.

Then, in your repository, start with `/agentic:brief`, or go straight to `/agentic:spec` for one
capability of a product you already have. Each skill drafts its document with you, has it
reviewed, corrects it and shows you the result to sign off.

## Update

```bash
claude plugin marketplace update michaelmarconi
claude plugin update agentic@michaelmarconi
```

To update automatically, run `/plugin`, open **Marketplaces**, select `michaelmarconi` and choose
**Enable auto-update**. New versions load in the next session, or after `/reload-plugins`.

Read [CHANGELOG.md](CHANGELOG.md) before you update. If a version needs changes to your
documents, its entry says what they are. Each version is also listed under
[Releases](https://github.com/michaelmarconi/agentic-engineering/releases).

<details>
<summary>If you installed it as <code>sdlc@sdlc</code></summary>

The plugin used to be called `sdlc`. Run `claude plugin marketplace remove sdlc`, which also takes
it out of your settings, including a repository's `.claude/settings.json`. Then install as above,
adding `--scope project` if you installed it that way, commit the settings change, and use
`/agentic:<name>` from now on. Never enable both `agentic@sdlc` and `agentic@michaelmarconi`: with
two plugins of the same name, Claude Code drops one copy's hooks. Your documents need no change.

</details>

## What it changes in your repository

- It writes only the lifecycle's documents and the practices you ask it to record, with any script
  and runner entry a recorded step needs, and the pull request template you agree to, and only when
  you run a skill or ask for one.
- `/agentic:build` commits to a branch of its own and pushes it. It never commits to the main
  branch, never opens a pull request and never merges.
- `/agentic:release` writes the version and release notes into the files your releasing practice
  names, commits them, never to the main branch, and pushes. It publishes only when the practice
  records a publish command and you say yes.
- `/agentic:deploy` runs your deploying practice's commands only on your yes, and its roll back at
  once if the recorded check fails.
- `/agentic:practices` adds an `@AGENTS.md` line to `CLAUDE.md`, creating it if there is none, so
  Claude reads the recorded practices.
- Review reports and end-of-run reports are kept in the session's scratchpad, a temporary folder
  Claude Code gives each session, outside your repository.
- Plugin hooks, small checks Claude Code runs automatically, point Claude to the lifecycle rules at
  the start of each session in a repository with a brief, a domain model or a spec, and refuse any status change the
  lifecycle does not allow.
- Nothing else is added, unless you install the plugin with `--scope project`.

## Feedback and contributing

Run `/agentic:feedback` to report a bug or suggest an improvement. It drafts a GitHub issue that
quotes nothing from your repository, shows it to you, and files it only when you agree. You can
also [open an issue](https://github.com/michaelmarconi/agentic-engineering/issues) directly.

Pull requests are not accepted from outside the project, because every change starts as a failing
evaluation case written from an issue. [CONTRIBUTING.md](CONTRIBUTING.md) says more, and where the
rules for working on the plugin live.

## Licence

Released under the [MIT licence](LICENSE).
