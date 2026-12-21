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
        self.assertEqual(root, os.path.join(self.temp, f"agentic-{os.getuid()}", SESSION))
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
        os.symlink(elsewhere, plugin_folder.fallback_root())
        with self.assertRaises(plugin_folder.FolderError):
            plugin_folder.root("", SESSION)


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


class ScriptAfterHook(Base):
    """A script Claude runs without --scratchpad, after a hook was told the scratchpad."""

    def test_finds_the_folder_the_hooks_use(self):
        # Claude can leave --scratchpad out; the script must still read what the hooks kept.
        plugin_folder.use_event({"scratchpad_dir": self.scratchpad, "session_id": SESSION})
        plugin_folder.reset()
        self.assertEqual(plugin_folder.root("", SESSION), os.path.join(self.scratchpad, "agentic"))

    def test_another_session_is_not_led_there(self):
        plugin_folder.use_event({"scratchpad_dir": self.scratchpad, "session_id": SESSION})
        self.assertEqual(plugin_folder.root("", "other"), plugin_folder.private("other"))

    def test_folder_gone_falls_back(self):
        plugin_folder.use_event({"scratchpad_dir": self.scratchpad, "session_id": SESSION})
        os.rmdir(os.path.join(self.scratchpad, "agentic"))
        os.rmdir(self.scratchpad)
        self.assertEqual(plugin_folder.root("", SESSION), plugin_folder.private(SESSION))

    def test_folder_not_in_a_scratchpad_is_not_followed(self):
        private = plugin_folder.private(SESSION)
        elsewhere = os.path.join(self.tmp.name, "elsewhere", "agentic")
        os.makedirs(elsewhere)
        with open(os.path.join(private, plugin_folder.POINTER), "w") as f:
            f.write(elsewhere)
        self.assertEqual(plugin_folder.root("", SESSION), private)


if __name__ == "__main__":
    unittest.main()
