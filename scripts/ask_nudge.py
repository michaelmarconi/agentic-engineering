#!/usr/bin/env python3
"""Remind the agent how to ask the person, just before a question is likely (docs/adrs/0067).

A hook cannot see which tools a session has, so it cannot tell a question wrongly asked in plain
text from one asked where there is no question tool. Instead this hook repeats the asking rule at
the moments a question is likely, as a note that changes nothing already said, so it is harmless
where there is no question tool, as in unattended runs:

- PostToolUse on the `Skill` tool, when the skill started is one that asks the person to settle
  questions (ASKING);
- UserPromptSubmit, when the person's message types such a skill's command, or when a
  "**Question N of M: ...**" line is in what the agent said since the person's last RECENT_TURNS
  messages in the session's transcript, so questions are under way.

progress_nudge.py adds the same note after every helper agent. Every other event passes.
"""

import argparse
import json
import os
import re
import sys

import review_relay

NOTE = (
    "If you ask the person a question now, ask it on AskUserQuestion if you have it: your proposal "
    "as the first option, marked Recommended; for a document's question, Accept, Ignore and Defer, "
    "the person's own answer going in the tool's typed box; and no closing line of answers in your "
    "text, even where other instructions say to end on a plain-text question. Without it, ask in "
    "words ending with the closing line, then on a decision card if you can post one, as the asking "
    "rule says. The Proposed line is one sentence, never a list.")
ASKING = ("brief", "spec", "adr", "plan", "spike", "practices", "build")
COMMAND = re.compile(r"(?:^\s*|<command-name>)/(?:[\w-]+:)?(%s)(?![\w-])" % "|".join(ASKING))
RECENT_TURNS = 3  # how many of the person's last messages, with the agent's replies, count as recent
TAIL = 1 << 20  # read at most this much of the end of the transcript


def asking_skill(name):
    """Whether a Skill tool's `skill` names an asking skill, with or without a plugin prefix."""
    return isinstance(name, str) and name.rsplit(":", 1)[-1] in ASKING


def person_message(entry):
    """Whether a transcript's user entry is the person's message, not a tool's result."""
    message = entry.get("message") if isinstance(entry.get("message"), dict) else {}
    content = message.get("content")
    if isinstance(content, list):
        return not any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content)
    return isinstance(content, str)


def recent_question(transcript):
    """Whether the agent put a numbered question since the person's last RECENT_TURNS messages."""
    try:
        with open(transcript, "rb") as f:
            f.seek(max(0, os.path.getsize(transcript) - TAIL))
            lines = f.read().decode("utf-8", "replace").splitlines()
    except (OSError, TypeError, ValueError):
        return False
    seen = 0
    for line in reversed(lines):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if isinstance(entry, dict) and entry.get("type") == "user" and person_message(entry):
            seen += 1
            if seen > RECENT_TURNS:
                return False
        if not isinstance(entry, dict) or entry.get("type") != "assistant":
            continue
        message = entry.get("message") if isinstance(entry.get("message"), dict) else {}
        content = message.get("content")
        blocks = [{"type": "text", "text": content}] if isinstance(content, str) else content
        for block in blocks if isinstance(blocks, list) else []:
            said = review_relay.said(block)
            if said and review_relay.QUESTION_LINE.search(said):
                return True
    return False


def output(event_name):
    return {"hookSpecificOutput": {"hookEventName": event_name, "additionalContext": NOTE}}


def handle(event):
    """The hook's output for one event, or None when no question is likely."""
    if not isinstance(event, dict):
        return None
    name = event.get("hook_event_name")
    if name == "PostToolUse" and event.get("tool_name") == "Skill":
        tool_input = event.get("tool_input") if isinstance(event.get("tool_input"), dict) else {}
        return output(name) if asking_skill(tool_input.get("skill")) else None
    if name == "UserPromptSubmit":
        prompt = event.get("prompt")
        if isinstance(prompt, str) and COMMAND.search(prompt):
            return output(name)
        return output(name) if recent_question(event.get("transcript_path")) else None
    return None


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__.split("\n\n")[0],
        epilog="Reads one Claude Code PostToolUse event for the Skill tool, or one UserPromptSubmit "
               "event, as JSON from stdin. Prints the note on how to ask, as JSON, when an asking "
               "skill starts or questions are under way, and nothing otherwise. Always exits 0.")
    parser.parse_args(argv)
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    out = handle(event)
    if out:
        print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
