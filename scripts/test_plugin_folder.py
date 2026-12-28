"""Tests for plugin_folder.py, which says where the plugin keeps the files it writes outside the
repository: the session's scratchpad (docs/adrs/0071)."""

import os
import stat
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plugin_folder  # noqa: E402

SESSION = "2f1c0a4e-1111-4222-8333-944455556666"


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.temp = os.path.join(self.tmp.name, "system-temp")
        os.makedirs(self.temp)
        patcher = mock.patch.object(plugin_folder.tempfile, "gettempdir", return_value=self.temp)
        patcher.start()
        self.addCleanup(patcher.stop)
        environ = mock.patch.dict(os.environ)
        environ.start()
        self.addCleanup(environ.stop)
        os.environ.pop("CLAUDE_CODE_TMPDIR", None)
        platform = mock.patch.object(plugin_folder.sys, "platform", "linux")
        platform.start()
        self.addCleanup(platform.stop)
        self.scratchpad = os.path.join(self.tmp.name, "claude-0", "-work-repo", SESSION, "scratchpad")
        os.makedirs(self.scratchpad)
        plugin_folder.reset()
        self.addCleanup(plugin_folder.reset)


class Given(Base):
    """A scratchpad path that Claude passes to a script."""

    def test_scratchpad_of_this_session(self):
        root = plugin_folder.root(self.scratchpad, SESSION)
        self.assertEqual(root, os.path.join(self.scratchpad, "agentic"))
        self.assertTrue(os.path.isdir(root))

    def test_trailing_slash_accepted(self):
        self.assertEqual(plugin_folder.root(self.scratchpad + "/", SESSION),
                         os.path.join(self.scratchpad, "agentic"))

    def test_scratchpad_with_no_session_id_in_its_path_accepted(self):
        # The desktop app's layout (docs/adrs/0071): the path names no session.
        desktop = os.path.join(self.tmp.name, "claude-0", "s", "398314914402", "scratchpad")
        os.makedirs(desktop)
        self.assertEqual(plugin_folder.root(desktop, SESSION), os.path.join(desktop, "agentic"))

    def test_file_named_scratchpad_refused(self):
        path = os.path.join(self.tmp.name, "s", "1", "scratchpad")
        os.makedirs(os.path.dirname(path))
        open(path, "w").close()
        with self.assertRaises(plugin_folder.FolderError):
            plugin_folder.root(path, SESSION)

    def test_mistyped_path_refused(self):
        mistyped = self.scratchpad.replace("/claude-0/", "/claude-0-")
        with self.assertRaises(plugin_folder.FolderError) as caught:
            plugin_folder.root(mistyped, SESSION)
        self.assertIn("does not exist", str(caught.exception))

    def test_folder_not_named_scratchpad_refused(self):
        other = os.path.join(self.tmp.name, SESSION, "notes")
        os.makedirs(other)
        with self.assertRaises(plugin_folder.FolderError):
            plugin_folder.root(other, SESSION)

    def test_no_session_refused(self):
        with self.assertRaises(plugin_folder.FolderError):
            plugin_folder.root(self.scratchpad, "")

    def test_none_given_falls_back_to_this_sessions_private_folder(self):
        root = plugin_folder.root("", SESSION)
        self.assertEqual(root, os.path.join(self.temp, f"claude-{os.getuid()}", "agentic", SESSION))
        self.assertTrue(plugin_folder.is_fallback(root))
        self.assertEqual(stat.S_IMODE(os.stat(plugin_folder.fallback_root()).st_mode) & 0o077, 0)

    def test_sessions_without_a_scratchpad_get_folders_of_their_own(self):
        self.assertNotEqual(plugin_folder.root("", SESSION), plugin_folder.root("", "another-session"))

    def test_scratchpad_that_cannot_be_written_falls_back(self):
        with mock.patch.object(plugin_folder, "writable", return_value=False):
            root = plugin_folder.root(self.scratchpad, SESSION)
        self.assertEqual(root, os.path.join(plugin_folder.fallback_root(), SESSION))

    def test_scratchpad_is_not_the_fallback(self):
        self.assertFalse(plugin_folder.is_fallback(plugin_folder.root(self.scratchpad, SESSION)))

    def test_fallback_others_can_open_is_refused(self):
        os.makedirs(plugin_folder.fallback_root())
        os.chmod(plugin_folder.fallback_root(), 0o755)
        with self.assertRaises(plugin_folder.FolderError):
            plugin_folder.root("", SESSION)

    def test_fallback_symlink_is_refused(self):
        elsewhere = os.path.join(self.tmp.name, "elsewhere")
        os.makedirs(elsewhere, mode=0o700)
        os.makedirs(plugin_folder.claude_temp(), mode=0o700)
        os.symlink(elsewhere, plugin_folder.fallback_root())
        with self.assertRaises(plugin_folder.FolderError):
            plugin_folder.root("", SESSION)


class OneFallbackForHooksAndScripts(Base):
    """Hooks and the scripts Claude runs find the same fallback folder, inside Claude Code's own
    temporary folder, wherever each is run from."""

    def claude_temp(self):
        return os.path.join(self.temp, f"claude-{os.getuid()}")

    def test_fallback_is_inside_claude_codes_own_folder(self):
        self.assertEqual(plugin_folder.fallback_root(), os.path.join(self.claude_temp(), "agentic"))

    def test_a_sandboxed_script_finds_the_hooks_folder(self):
        # A hook runs with the system's temporary folder; Bash in Claude Code's sandbox is given
        # Claude Code's own folder as its temporary folder, and names it again in CLAUDE_CODE_TMPDIR.
        plugin_folder.use_event({"session_id": SESSION})
        hooks = plugin_folder.current()
        with mock.patch.object(plugin_folder.tempfile, "gettempdir", return_value=self.claude_temp()), \
                mock.patch.dict(os.environ, {"CLAUDE_CODE_TMPDIR": self.claude_temp()}):
            self.assertEqual(plugin_folder.root("", SESSION), hooks)

    def test_a_script_in_a_sandbox_with_no_claude_code_variable_finds_the_hooks_folder(self):
        plugin_folder.use_event({"session_id": SESSION})
        hooks = plugin_folder.current()
        with mock.patch.object(plugin_folder.tempfile, "gettempdir", return_value=self.claude_temp()):
            self.assertEqual(plugin_folder.root("", SESSION), hooks)

    def test_the_persons_own_temporary_folder_setting_is_followed(self):
        mine = os.path.join(self.tmp.name, "mine")
        os.makedirs(mine)
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_TMPDIR": mine}):
            self.assertEqual(plugin_folder.fallback_root(),
                             os.path.join(mine, f"claude-{os.getuid()}", "agentic"))

    def test_macos_uses_tmp_whatever_the_system_says(self):
        with mock.patch.object(plugin_folder.sys, "platform", "darwin"):
            self.assertEqual(plugin_folder.claude_temp(), f"/tmp/claude-{os.getuid()}")

    def test_claude_folder_others_can_only_read_is_used(self):
        # The plugin's own folder inside it is still private.
        os.makedirs(self.claude_temp())
        os.chmod(self.claude_temp(), 0o755)
        plugin_folder.root("", SESSION)
        self.assertEqual(stat.S_IMODE(os.stat(plugin_folder.fallback_root()).st_mode) & 0o077, 0)

    def test_claude_folder_others_can_write_is_refused_without_advice_to_delete_it(self):
        # It holds every open session's scratchpad.
        os.makedirs(self.claude_temp())
        os.chmod(self.claude_temp(), 0o777)
        with self.assertRaises(plugin_folder.FolderError) as caught:
            plugin_folder.root("", SESSION)
        self.assertNotIn("delete", str(caught.exception))

    def test_claude_folder_that_is_a_link_is_refused(self):
        elsewhere = os.path.join(self.tmp.name, "elsewhere")
        os.makedirs(elsewhere, mode=0o700)
        os.symlink(elsewhere, self.claude_temp())
        with self.assertRaises(plugin_folder.FolderError):
            plugin_folder.root("", SESSION)

    def test_claude_folder_made_private_when_missing(self):
        plugin_folder.root("", SESSION)
        self.assertEqual(stat.S_IMODE(os.stat(self.claude_temp()).st_mode) & 0o077, 0)


class NoOtherTemporaryFolder(unittest.TestCase):
    """Only plugin_folder.py works out a temporary folder, so hooks and scripts can't disagree."""

    def test_no_other_script_asks_for_a_temporary_folder(self):
        plugin = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        found = []
        for folder in [os.path.join(plugin, "scripts")] + [
                os.path.join(plugin, "skills", name, "scripts") for name in sorted(os.listdir(os.path.join(plugin, "skills")))]:
            if not os.path.isdir(folder):
                continue
            for name in sorted(os.listdir(folder)):
                # failed_check_evals.py is the maintainer's tool for a temporary copy of the plugin,
                # never run in a person's session.
                if not name.endswith(".py") or name.startswith("test_") or \
                        name in ("plugin_folder.py", "failed_check_evals.py"):
                    continue
                with open(os.path.join(folder, name), encoding="utf-8") as handle:
                    for number, line in enumerate(handle, 1):
                        place = f"{os.path.relpath(os.path.join(folder, name), plugin)}:{number}"
                        if "gettempdir" in line or "TMPDIR" in line:
                            found.append(place)
                        elif ("mkdtemp(" in line or "TemporaryDirectory(" in line) and "dir=" not in line:
                            found.append(place)
        self.assertEqual(found, [])


class FromEvent(Base):
    """A hook's event, whose scratchpad Claude Code itself names."""

    def test_event_scratchpad_used(self):
        plugin_folder.use_event({"scratchpad_dir": self.scratchpad, "session_id": SESSION})
        self.assertEqual(plugin_folder.current(), os.path.join(self.scratchpad, "agentic"))

    def test_event_scratchpad_not_checked_against_the_session(self):
        # Claude Code names it, so it needs no check, and an agent's event carries the main session's.
        plugin_folder.use_event({"scratchpad_dir": self.scratchpad, "session_id": "other"})
        self.assertEqual(plugin_folder.current(), os.path.join(self.scratchpad, "agentic"))

    def test_event_without_scratchpad_falls_back_like_a_script(self):
        plugin_folder.use_event({"session_id": SESSION})
        self.assertEqual(plugin_folder.current(), plugin_folder.root("", SESSION))

    def test_event_scratchpad_that_cannot_be_written_falls_back_like_a_script(self):
        with mock.patch.object(plugin_folder, "writable", return_value=False):
            plugin_folder.use_event({"scratchpad_dir": self.scratchpad, "session_id": SESSION})
            self.assertEqual(plugin_folder.current(), plugin_folder.root(self.scratchpad, SESSION))

    def test_unusable_fallback_keeps_nothing(self):
        os.makedirs(plugin_folder.fallback_root())
        os.chmod(plugin_folder.fallback_root(), 0o755)
        plugin_folder.use_event({"session_id": SESSION})
        self.assertIsNone(plugin_folder.current())

    def test_nothing_used_yet_keeps_nothing(self):
        self.assertIsNone(plugin_folder.current())


if __name__ == "__main__":
    unittest.main()
