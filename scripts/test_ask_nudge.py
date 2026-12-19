"""Tests for ask_nudge.py, the hook that reminds the agent how to ask just before a question is
likely (docs/adrs/0067)."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "ask_nudge.py")
sys.path.insert(0, HERE)
import ask_nudge  # noqa: E402

QUESTION = ("**Question 2 of 3: how often a failed pull is retried**\n\nContext.\n\n"
            "> **Proposed:** Retry three times.\n>\n> **Why:** It is enough.\n\nRetry three times?")


def skill(name):
    return {"hook_event_name": "PostToolUse", "tool_name": "Skill", "tool_input": {"skill": name}}


def assistant(*blocks):
    return {"type": "assistant", "message": {"role": "assistant", "content": list(blocks)}}


def user(text):
    return {"type": "user", "message": {"role": "user", "content": text}}


def text(words):
    return {"type": "text", "text": words}


def note_of(out, event_name):
    assert out is not None, "no note"
    assert out["hookSpecificOutput"]["hookEventName"] == event_name
    return out["hookSpecificOutput"]["additionalContext"]


class Transcript(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def transcript(self, *entries):
        path = os.path.join(self.dir.name, "t.jsonl")
        with open(path, "w", encoding="utf-8") as f:
            for entry in entries:
                f.write(json.dumps(entry) + "\n")
        return path

    def prompt(self, words, *entries):
        return {"hook_event_name": "UserPromptSubmit", "prompt": words,
                "transcript_path": self.transcript(*entries) if entries else None}


class Note(unittest.TestCase):
    def test_note_names_the_tool_its_order_and_the_one_sentence_proposal(self):
        for part in ("AskUserQuestion", "Recommended", "Accept, Ignore and Defer", "typed box",
                     "no closing line", "decision card", "one sentence, never a list"):
            self.assertIn(part, ask_nudge.NOTE)

    def test_without_the_tool_the_closing_line_is_written_even_with_a_card(self):
        # A card has no typed box, so the closing line lets an own answer typed as a message be saved.
        self.assertIn("Without it, ask in words ending with the closing line, then on a decision card "
                      "if you can post one", ask_nudge.NOTE)


class SkillStart(unittest.TestCase):
    def test_an_asking_skill_brings_the_note(self):
        for name in ("agentic:brief", "agentic:domain", "agentic:spec", "agentic:adr", "agentic:plan", "agentic:spike",
                     "agentic:practices", "agentic:build", "spec", "another-plugin:plan"):
            self.assertEqual(note_of(ask_nudge.handle(skill(name)), "PostToolUse"), ask_nudge.NOTE, name)

    def test_any_other_skill_passes(self):
        for name in ("agentic:audit", "agentic:verify", "agentic:release", "code-review", "", None):
            self.assertIsNone(ask_nudge.handle(skill(name)), name)

    def test_another_tool_passes(self):
        self.assertIsNone(ask_nudge.handle(dict(skill("agentic:spec"), tool_name="Bash")))


class PersonMessage(Transcript):
    def test_a_typed_asking_command_brings_the_note(self):
        for words in ("/agentic:spec docs/specs/a.spec.md review it",
                      "<command-name>/agentic:plan</command-name>\n<command-args>x</command-args>",
                      "<command-message>agentic:spec</command-message>\n"
                      "<command-name>/agentic:spec</command-name>"):
            self.assertEqual(note_of(ask_nudge.handle(self.prompt(words)), "UserPromptSubmit"),
                             ask_nudge.NOTE, words)

    def test_another_command_or_plain_message_with_no_questions_passes(self):
        for words in ("/agentic:audit", "/code-review", "please tidy the README",
                      "Here is the log: <command-name>/agentic:plan</command-name> why did it fail?"):
            self.assertIsNone(ask_nudge.handle(self.prompt(words, user("hi"), assistant(text("Done.")))), words)

    def test_a_message_after_a_question_brings_the_note(self):
        event = self.prompt("Accept", user("/agentic:adr"), assistant(text(QUESTION)))
        self.assertEqual(note_of(ask_nudge.handle(event), "UserPromptSubmit"), ask_nudge.NOTE)

    def test_a_question_a_few_turns_back_still_counts(self):
        # Issue #162: a clarifying question answered with no question in it, then "ok", then the
        # next decision; the earlier question line is still among the recent turns.
        event = self.prompt("ok", assistant(text(QUESTION)), user("Where does the 60-second limit come from?"),
                            assistant(text("It comes from the client's timeout.")))
        self.assertIsNotNone(ask_nudge.handle(event))

    def test_tool_calls_within_a_turn_do_not_use_up_the_window(self):
        # Each content block is its own transcript entry: one reply that reads many files is still
        # one turn.
        reads = [assistant({"type": "tool_use", "name": "Read", "input": {"file_path": f"f{n}"}})
                 for n in range(30)]
        event = self.prompt("ok", assistant(text(QUESTION)), user("Why 60 seconds?"), *reads,
                            assistant(text("It comes from the client's timeout.")))
        self.assertIsNotNone(ask_nudge.handle(event))

    def test_entries_the_person_did_not_write_do_not_use_up_the_window(self):
        meta = [dict(user([text("skill body")]), isMeta=True),
                user("<command-name>/agentic:spec</command-name>"),
                user("<local-command-stdout>done</local-command-stdout>"),
                user("[Request interrupted by user]"),
                user("<system-reminder>x</system-reminder>")]
        event = self.prompt("ok", assistant(text(QUESTION)), *meta, user("Why 60 seconds?"),
                            assistant(text("It comes from the client's timeout.")))
        self.assertIsNotNone(ask_nudge.handle(event))

    def test_the_message_being_sent_does_not_use_up_the_window(self):
        entries = [assistant(text(QUESTION))]
        for n in range(ask_nudge.RECENT_TURNS - 1):
            entries += [user(f"step {n}"), assistant(text(f"Did step {n}."))]
        self.assertIsNotNone(ask_nudge.handle(self.prompt("next", *entries, user("next"))))

    def test_a_question_posted_by_a_tool_counts(self):
        # In a project thread the agent speaks through a tool such as post_message.
        posted = {"type": "tool_use", "name": "mcp__hearthbot__post_message", "input": {"text": QUESTION}}
        self.assertIsNotNone(ask_nudge.handle(self.prompt("Accept", assistant(posted))))

    def test_a_question_written_into_a_file_does_not_count(self):
        written = {"type": "tool_use", "name": "Write", "input": {"file_path": "x.md", "content": QUESTION}}
        self.assertIsNone(ask_nudge.handle(self.prompt("go on", assistant(written))))

    def test_a_question_long_past_does_not_count(self):
        entries = [assistant(text(QUESTION))]
        for n in range(ask_nudge.RECENT_TURNS + 1):
            entries += [user(f"step {n}"), assistant(text(f"Did step {n}."))]
        self.assertIsNone(ask_nudge.handle(self.prompt("next", *entries)))

    def test_a_missing_or_broken_transcript_passes(self):
        self.assertIsNone(ask_nudge.handle(self.prompt("Accept")))
        path = os.path.join(self.dir.name, "bad.jsonl")
        with open(path, "w", encoding="utf-8") as f:
            f.write("not json\n[]\n")
        self.assertIsNone(ask_nudge.handle({"hook_event_name": "UserPromptSubmit", "prompt": "x",
                                            "transcript_path": path}))


class Command(Transcript):
    def run_hook(self, payload):
        return subprocess.run([sys.executable, SCRIPT], input=payload, capture_output=True, text=True)

    def test_the_command_prints_the_note_as_json(self):
        result = self.run_hook(json.dumps(skill("agentic:plan")))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["hookSpecificOutput"]["additionalContext"], ask_nudge.NOTE)

    def test_the_command_prints_nothing_otherwise_or_for_bad_input(self):
        for payload in (json.dumps(skill("agentic:audit")), "not json", "[]", ""):
            result = self.run_hook(payload)
            self.assertEqual((result.returncode, result.stdout), (0, ""), payload)

    def test_help_names_what_it_reads_and_prints(self):
        result = subprocess.run([sys.executable, SCRIPT, "--help"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        for part in ("PostToolUse", "UserPromptSubmit", "exits 0"):
            self.assertIn(part, result.stdout)


class Registered(unittest.TestCase):
    def test_hooks_json_runs_it_on_skills_and_on_every_message(self):
        with open(os.path.join(HERE, "..", "hooks", "hooks.json"), encoding="utf-8") as f:
            hooks = json.load(f)["hooks"]

        def runs(event, matcher=None):
            return any("ask_nudge.py" in h["command"] for entry in hooks[event]
                       if entry.get("matcher") == matcher for h in entry["hooks"])
        self.assertTrue(runs("PostToolUse", "Skill"))
        self.assertTrue(runs("UserPromptSubmit"))


if __name__ == "__main__":
    unittest.main()
