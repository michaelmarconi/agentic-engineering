"""Where the plugin keeps the files it writes outside the repository (docs/adrs/0071).

Every such file, a build's, audit's or verify run's report and every record a hook keeps during a
session, goes under `agentic/` in the session's scratchpad: the folder Claude Code gives each
session for temporary files, which it clears when it chooses. Nothing the plugin writes there is
meant to last beyond the session.

Hooks are told the scratchpad by Claude Code, as `scratchpad_dir` in their event: each hook's
`main` calls `use_event(event)` once, and the code it runs asks `current()`. Scripts that Claude
runs are told it by Claude, as `--scratchpad`, and call `root(path, session)`, which refuses a path
that is not an existing folder named `scratchpad`, since Claude can mistype a long path. It does not
look for the session id in the path: the desktop app's scratchpad has none. With no scratchpad, or
one that can't be written, as in a sandbox, both use a folder of this session's own inside
`agentic-<user id>` in the system's temporary folder, made so only this user can open it, so other
users can neither read a file there nor put one in its place, and no other session finds it.

Claude can leave `--scratchpad` out even when its instructions name one, and the script would then
look in the private folder while the hooks kept their records in the scratchpad. So when a hook
uses a scratchpad, it notes that folder in the session's private folder (`POINTER`), and a script
given no scratchpad follows the note, if it still names an existing, writable `agentic/` folder in a folder
named `scratchpad`.

This module has no command; the hooks and scripts import it.
"""

import os
import tempfile

FOLDER = "agentic"
POINTER = "scratchpad-folder"
_current = None


class FolderError(Exception):
    """The folder can't be used; the message says why."""


def user_id():
    return os.getuid() if hasattr(os, "getuid") else os.environ.get("USERNAME", "user")


def fallback_root():
    return os.path.join(tempfile.gettempdir(), f"agentic-{user_id()}")


def session_name(session):
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in str(session or "unknown"))[:100]


def trusted(folder):
    """Whether `folder` is a real folder that only this user can open."""
    try:
        info = os.lstat(folder)
    except OSError:
        return False
    if not hasattr(os, "getuid"):
        return os.path.isdir(folder) and not os.path.islink(folder)
    return os.path.isdir(folder) and not os.path.islink(folder) and info.st_uid == os.getuid() \
        and not info.st_mode & 0o077


def is_fallback(root):
    return os.path.dirname(os.path.normpath(root)) == os.path.normpath(fallback_root())


def writable(folder):
    try:
        os.makedirs(folder, exist_ok=True)
        os.rmdir(tempfile.mkdtemp(dir=folder))
        return True
    except OSError:
        return False


def private(session):
    """This session's folder inside the private fallback folder."""
    folder = fallback_root()
    try:
        os.makedirs(folder, mode=0o700, exist_ok=True)
    except OSError as error:
        raise FolderError(f"{folder} can't be made ({error.strerror or error})")
    if not trusted(folder):
        raise FolderError(f"{folder} is not a folder only you can open; delete it and run again")
    return made(os.path.join(folder, session_name(session)))


def made(folder):
    try:
        os.makedirs(folder, exist_ok=True)
    except OSError as error:
        raise FolderError(f"{folder} can't be made ({error.strerror or error})")
    return folder


def root(scratchpad, session):
    """The plugin's folder for a script Claude runs: `agentic/` in `scratchpad`, which must be an
    existing folder named `scratchpad`, or the private fallback when no scratchpad is given."""
    if not scratchpad:
        return noted(session) or private(session)
    path = os.path.normpath(scratchpad)
    if not session:
        raise FolderError("no session id was given; pass --session")
    if not os.path.isdir(path):
        raise FolderError(f"the scratchpad {scratchpad} does not exist; pass the folder your instructions name")
    if os.path.basename(path) != "scratchpad":
        raise FolderError(f"{scratchpad} is not a folder named scratchpad; pass the folder your "
                          f"instructions name")
    return in_scratchpad(path, session)


def in_scratchpad(path, session):
    folder = os.path.join(path, FOLDER)
    return folder if writable(folder) else private(session)


def note(session, folder):
    """Note `folder`, a hook's, for a script of this session given no scratchpad."""
    if is_fallback(folder):
        return
    try:
        with open(os.path.join(private(session), POINTER), "w", encoding="utf-8") as handle:
            handle.write(folder)
    except (OSError, FolderError):
        pass


def noted(session):
    """The folder a hook of this session noted, if it can still be used, else None."""
    try:
        with open(os.path.join(private(session), POINTER), encoding="utf-8") as handle:
            folder = handle.read().strip()
    except (OSError, FolderError):
        return None
    usable = os.path.basename(folder) == FOLDER \
        and os.path.basename(os.path.dirname(folder)) == "scratchpad" \
        and os.path.isdir(folder) and writable(folder)
    return folder if usable else None


def reset():
    global _current
    _current = None


def use_event(event):
    """Take the folder from a hook's event; with none usable, `current()` gives None."""
    global _current
    scratchpad = event.get("scratchpad_dir") if isinstance(event, dict) else None
    try:
        session = event.get("session_id") if isinstance(event, dict) else None
        if isinstance(scratchpad, str) and scratchpad:
            _current = in_scratchpad(os.path.normpath(scratchpad), session)
            note(session, _current)
        else:
            _current = private(session)
    except FolderError:
        _current = None


def current():
    """The plugin's folder for this hook run, or None when it has none."""
    return _current
