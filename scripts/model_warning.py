#!/usr/bin/env python3
"""Warn the person once per session when the plugin runs on a model it does not support.

Claude Code runs this on three hook events (docs/adrs/0076). It never blocks anything:

- PostToolUse, after every tool call. Claude Code names the model that made the call. A call from
  the main session is held to the supported Opus. A call from one of the plugin's agents, which
  carries an `agent_id`, is held to the model its own definition names; what a hook adds there
  reaches only the agent, so a mismatch is kept for the main session's next event. On a mismatch
  the person is shown one line, and Claude is asked to say it too, since in a Claude project
  thread the person sees only Claude's replies.
- Stop, when Claude finishes a reply with a mismatch not yet told. The person is shown the line, and
  the next message asks Claude to say it.
- UserPromptSubmit, for that request, and to notice one of the plugin's commands being typed.

A name that tells no version, such as a cloud provider's own profile name, is passed over.
SessionStart does not reliably name the model, so the warning can't come sooner. It warns only
where the plugin is in use: in a repository that uses the lifecycle (session_map.py's test), or
once one of the plugin's skills or agents has run in the session.

It keeps one marker file per fact in models/<session id>/ in the plugin's folder (plugin_folder.py),
since agents run side by side and may finish together. With no usable folder it says nothing, as it
could not tell whether it had already warned.
"""

import argparse
import json
import os
import re
import sys

import models
import plugin_folder
import repository
import saved_records
import session_map

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
AGENTS = os.path.join(ROOT, "agents")
SKILLS = os.path.join(ROOT, "skills")
PREFIX = "agentic:"
TYPED = re.compile(r"\s*(?:<command-message>[^<]*</command-message>\s*)?(?:<command-name>)?"
                   r"/agentic:([\w-]+)(?![\w:-])")

IN_USE, AGENT, WARNED, TELL = "in-use", "agent-mismatch", "warned", "tell-claude"
SESSION_LINE = ("The agentic plugin is tested on Claude {supported} only, and this session runs on "
                "{model}. It carries on, but its results on this model are untested.")
AGENT_LINE = ("The agentic plugin's {agent} agent is tested on Claude {supported} only, and it ran on "
              "{model}. The plugin carries on, but its results on this model are untested.")
ASK = "Tell the person this once, in one line of your next reply, then carry on as you were: "


def folder(session):
    data = plugin_folder.current()
    return os.path.join(data, "models", plugin_folder.session_name(session)) if data and session else None


def mark(where, name, text=""):
    """Leave the marker `name`; True only for the one caller that made it."""
    try:
        if not os.path.isdir(where):
            os.makedirs(where, exist_ok=True)
            saved_records.prune(os.path.dirname(where))
        with open(os.path.join(where, name), "x", encoding="utf-8") as handle:
            handle.write(text)
        return True
    except OSError:
        return False


def marked(where, name):
    """The marker's text, or None when it was never left."""
    try:
        with open(os.path.join(where, name), encoding="utf-8") as handle:
            return handle.read()
    except OSError:
        return None


def is_skill(name):
    return bool(name) and os.path.isfile(os.path.join(SKILLS, name, "SKILL.md"))


def starts_a_skill(event):
    """Whether this Skill call or typed command starts one of the plugin's skills."""
    if event.get("tool_name") == "Skill":
        tool_input = event.get("tool_input")
        name = tool_input.get("skill") if isinstance(tool_input, dict) else None
        return isinstance(name, str) and name.startswith(PREFIX) and is_skill(name[len(PREFIX):])
    typed = TYPED.match(event["prompt"]) if isinstance(event.get("prompt"), str) else None
    return bool(typed) and is_skill(typed.group(1))


def in_use(where):
    return marked(where, IN_USE) is not None or any(
        session_map.uses_lifecycle(project) for project in repository.session_folders())


def note_agent(where, event):
    """Keep a mismatch of one of the plugin's agents for the main session."""
    kind = event.get("agent_type")
    if not isinstance(kind, str) or not kind.startswith(PREFIX):
        return
    name = kind[len(PREFIX):]
    supported = models.agent_model(AGENTS, name)
    if not supported:
        return
    mark(where, IN_USE)
    if not models.same(event["model"], supported):
        mark(where, AGENT, AGENT_LINE.format(
            agent=name, supported=models.plain(supported), model=event["model"]))


def mismatch(where, model):
    """The line to show: the session's own mismatch, else one kept from an agent, else None."""
    if not models.same(model, models.OPUS):
        return SESSION_LINE.format(supported=models.plain(models.OPUS), model=model)
    return marked(where, AGENT)


def added(name, line):
    return {"hookSpecificOutput": {"hookEventName": name, "additionalContext": ASK + line}}


def handle(event):
    """The hook's output for one event, or None when there is nothing to say."""
    name = event.get("hook_event_name")
    where = folder(event.get("session_id"))
    if not where:
        return None
    if name == "UserPromptSubmit":
        if starts_a_skill(event):
            mark(where, IN_USE)
        line = marked(where, TELL)
        if not line:
            return None
        try:
            os.remove(os.path.join(where, TELL))
        except OSError:
            return None
        return added(name, line)
    model = event.get("model")
    if name not in ("PostToolUse", "Stop") or not isinstance(model, str) or not models.version(model):
        return None
    if event.get("agent_id"):
        note_agent(where, event)
        return None
    if starts_a_skill(event):
        mark(where, IN_USE)
    line = mismatch(where, model)
    if not line or marked(where, WARNED) is not None or not in_use(where) or not mark(where, WARNED):
        return None
    if name == "Stop":
        mark(where, TELL, line)
        return {"systemMessage": line}
    return {"systemMessage": line, **added(name, line)}


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__.split("\n\n")[0],
        epilog="Reads one Claude Code PostToolUse, Stop or UserPromptSubmit event as JSON from stdin. "
               "Prints the warning as JSON when it is due, and nothing otherwise. Always exits 0.")
    parser.parse_args(argv)
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    if not isinstance(event, dict):
        return 0
    plugin_folder.use_event(event)
    out = handle(event)
    if out:
        print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
