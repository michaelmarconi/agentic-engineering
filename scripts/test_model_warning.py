"""Tests for model_warning.py, the one warning on a model the release does not support
(docs/adrs/0076)."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model_warning  # noqa: E402
import models  # noqa: E402
import plugin_folder  # noqa: E402

OTHER = "claude-opus-5-5"
SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model_warning.py")


class Base(unittest.TestCase):
    lifecycle = True

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.scratchpad = os.path.join(self.tmp.name, "scratchpad")
        self.project = os.path.join(self.tmp.name, "project")
        os.makedirs(self.scratchpad)
        os.makedirs(os.path.join(self.project, "docs"))
        if self.lifecycle:
            open(os.path.join(self.project, "docs", "brief.md"), "w").close()
        environ = mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": self.project})
        environ.start()
        self.addCleanup(environ.stop)
        self.addCleanup(plugin_folder.reset)

    def send(self, name, model=OTHER, session="s1", **more):
        event = {"hook_event_name": name, "session_id": session, "scratchpad_dir": self.scratchpad, **more}
        if model:
            event["model"] = model
        plugin_folder.use_event(event)
        return model_warning.handle(event)

    def tool(self, tool="Read", **more):
        return self.send("PostToolUse", tool_name=tool, **more)

    def agent(self, model, kind="agentic:adr-reviewer", **more):
        return self.tool(model=model, agent_id="a1", agent_type=kind, **more)

    def assertWarns(self, out, *words):
        self.assertIsNotNone(out)
        for word in words:
            self.assertIn(word, out["systemMessage"])


class InUse(Base):
    """A repository that follows the lifecycle."""

    def test_warns_the_person_and_asks_claude_to_say_it(self):
        out = self.tool()
        self.assertWarns(out, OTHER, models.plain(models.OPUS))
        self.assertEqual(out["hookSpecificOutput"]["hookEventName"], "PostToolUse")
        self.assertIn(out["systemMessage"], out["hookSpecificOutput"]["additionalContext"])

    def test_never_blocks(self):
        for out in (self.tool(), self.send("Stop", session="s2")):
            self.assertNotIn("decision", out)
            self.assertNotIn("continue", out)

    def test_one_line(self):
        self.assertNotIn("\n", self.tool()["systemMessage"])

    def test_once_per_session(self):
        self.assertWarns(self.tool())
        self.assertIsNone(self.tool())
        self.assertIsNone(self.send("Stop"))
        self.assertIsNone(self.send("UserPromptSubmit", model=None, prompt="hi"))
        self.assertWarns(self.tool(session="s2"))

    def test_silent_on_the_supported_model(self):
        self.assertIsNone(self.tool(model=models.OPUS))
        self.assertIsNone(self.tool(model=models.OPUS + "[1m]"))
        self.assertIsNone(self.send("Stop", model=models.OPUS))

    def test_a_session_on_the_reviewers_model_is_warned(self):
        self.assertWarns(self.tool(model=models.SONNET), models.SONNET)

    def test_silent_when_the_model_is_not_told(self):
        self.assertIsNone(self.tool(model=None))

    def test_silent_when_the_name_tells_no_version(self):
        for model in ("arn:aws:bedrock:eu-west-1:123456789012:application-inference-profile/abc", "<synthetic>"):
            self.assertIsNone(self.tool(model=model))
            self.agent(model)
        self.assertIsNone(self.tool(model=models.OPUS))

    def test_a_switch_to_another_model_later_is_warned(self):
        self.assertIsNone(self.tool(model=models.OPUS))
        self.assertWarns(self.tool())

    def test_silent_with_nowhere_to_record_it(self):
        with mock.patch.object(plugin_folder, "current", return_value=None):
            self.assertIsNone(model_warning.handle(
                {"hook_event_name": "PostToolUse", "session_id": "s1", "model": OTHER, "tool_name": "Read"}))


class FinishedReply(Base):
    """A mismatch not yet told when Claude finishes its reply."""

    def test_person_told_at_once_and_claude_on_the_next_message(self):
        out = self.send("Stop")
        self.assertWarns(out, OTHER)
        self.assertNotIn("hookSpecificOutput", out)
        told = self.send("UserPromptSubmit", model=None, prompt="hi")
        self.assertEqual(told["hookSpecificOutput"]["hookEventName"], "UserPromptSubmit")
        self.assertIn(OTHER, told["hookSpecificOutput"]["additionalContext"])
        self.assertNotIn("systemMessage", told)
        self.assertIsNone(self.send("UserPromptSubmit", model=None, prompt="hi"))
        self.assertIsNone(self.tool())


class Agents(Base):
    def test_mismatch_is_kept_for_the_main_sessions_next_tool_call(self):
        self.assertIsNone(self.agent("claude-sonnet-5-5"))
        out = self.tool(model=models.OPUS, tool="Agent")
        self.assertWarns(out, "claude-sonnet-5-5", "adr-reviewer", models.plain(models.SONNET))
        self.assertIsNone(self.tool(model=models.OPUS))

    def test_mismatch_is_told_when_the_reply_finishes_first(self):
        self.agent("claude-sonnet-5-5")
        self.assertWarns(self.send("Stop", model=models.OPUS), "claude-sonnet-5-5")

    def test_each_agent_is_held_to_its_own_definition(self):
        self.agent(models.SONNET)
        self.agent(models.OPUS, kind="agentic:verifier")
        self.assertIsNone(self.tool(model=models.OPUS))
        self.agent(models.SONNET, kind="agentic:verifier")
        self.assertWarns(self.tool(model=models.OPUS), "verifier", models.plain(models.OPUS))

    def test_other_agents_are_not_the_plugins_concern(self):
        for kind in ("general-purpose", "other:adr-reviewer", "agentic:unknown", None):
            self.assertIsNone(self.agent("claude-haiku-5-5", kind=kind))
        self.assertIsNone(self.tool(model=models.OPUS))


class NotInUse(Base):
    lifecycle = False

    def test_silent(self):
        self.assertIsNone(self.tool())
        self.assertIsNone(self.send("Stop"))
        self.assertIsNone(self.tool(tool="Skill", tool_input={"skill": "other:spec"}))

    def test_warned_once_claude_runs_one_of_the_skills(self):
        self.assertWarns(self.tool(tool="Skill", tool_input={"skill": "agentic:spec"}))

    def test_warned_once_the_person_types_one_of_the_commands(self):
        for n, prompt in enumerate(("/agentic:spec invoices",
                                    "<command-message>agentic:spec</command-message>\n"
                                    "<command-name>/agentic:spec</command-name>")):
            session = f"typed{n}"
            self.assertIsNone(self.send("UserPromptSubmit", model=None, prompt=prompt, session=session))
            self.assertWarns(self.tool(session=session))

    def test_other_commands_do_not_count(self):
        self.send("UserPromptSubmit", model=None, prompt="/other:spec and /specs")
        self.assertIsNone(self.tool())
        # Without the prefix it may be Claude Code's own command, such as /plan.
        self.send("UserPromptSubmit", model=None, prompt="/plan a login page")
        self.assertIsNone(self.tool())

    def test_warned_once_one_of_the_agents_runs(self):
        self.agent(models.SONNET)
        self.assertWarns(self.tool())


class Command(Base):
    def run_hook(self, text):
        return subprocess.run([sys.executable, SCRIPT], input=text, capture_output=True, text=True)

    def test_prints_the_warning(self):
        done = self.run_hook(json.dumps({"hook_event_name": "PostToolUse", "session_id": "s1", "model": OTHER,
                                         "tool_name": "Read", "scratchpad_dir": self.scratchpad}))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn(OTHER, json.loads(done.stdout)["systemMessage"])

    def test_anything_else_prints_nothing(self):
        for text in ("", "not json", "[]", "{}"):
            done = self.run_hook(text)
            self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "", ""), text)

    def test_registered_for_every_event_it_needs(self):
        with open(os.path.join(os.path.dirname(SCRIPT), "..", "hooks", "hooks.json"), encoding="utf-8") as handle:
            hooks = json.load(handle)["hooks"]
        for name in ("PostToolUse", "Stop", "UserPromptSubmit"):
            self.assertTrue(any("model_warning.py" in hook["command"] for entry in hooks.get(name, [])
                                if entry.get("matcher") in (None, "", "*") for hook in entry["hooks"]), name)


if __name__ == "__main__":
    unittest.main()
