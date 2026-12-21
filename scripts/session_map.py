#!/usr/bin/env python3
"""Point Claude to the lifecycle rules at the start of a session.

Claude Code runs this as a SessionStart hook. It tells Claude to read the plugin's
docs/lifecycle.md, giving the page's full path, only when the project uses the lifecycle, that is, when it has docs/brief.md, docs/domain.md or a spec under
docs/specs/ whose frontmatter has a lifecycle status. It looks at the top of the git repository
holding the session folder, even when the session started in a subfolder such as one app of a
monorepo; when the session folder is in no repository, it looks there and in each git repository
directly inside it, as in a Claude project thread, whose session folder holds each repository one
level down (docs/adrs/0046).

It gives a short pointer rather than the page itself: Claude Code cuts a SessionStart message over
10,000 characters down to a 2,000-character preview, so the page sent whole would arrive cut
short (docs/adrs/0074).

In any other project it prints nothing, so installing the plugin costs other projects nothing.

On Python 3.6, in any project, it also warns the person, because the plugin's other
scripts use calls that Python 3.6 lacks and would fail.
"""

import argparse
import json
import os
import sys

import repository
from status_check import SPEC_STATUSES, STATUSES, lifecycle_status

# A spec counts with a status specs had before, too, so its project still gets the rules that say
# how to bring it up to date.
KNOWN = SPEC_STATUSES + STATUSES

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MAP = os.path.realpath(os.path.join(ROOT, "docs", "lifecycle.md"))

POINTER = (
    "This project uses the agentic plugin's lifecycle. Its rules are on the lifecycle page, {path}. "
    "Read that page in full with Read before your first reply in this session, and before you "
    "start any of the plugin's skills: the skills point to its sections and rely on them. Where "
    "anything says the lifecycle page, it means this file."
)

MINIMUM = (3, 7)


def version_warning():
    """The warning to give on a Python too old for the plugin, or None."""
    if tuple(sys.version_info[:2]) >= MINIMUM:
        return None
    needed = ".".join(str(part) for part in MINIMUM)
    found = ".".join(str(part) for part in sys.version_info[:3])
    return (f"The agentic plugin needs Python {needed} or later, but python3 here is {found}, so "
            f"its checks will fail. Install a newer Python 3 as python3.")


def uses_lifecycle(project):
    if any(os.path.isfile(os.path.join(project, "docs", name)) for name in ("brief.md", "domain.md")):
        return True
    for folder, _, files in os.walk(os.path.join(project, "docs", "specs")):
        for name in files:
            if name.endswith(".spec.md"):
                try:
                    with open(os.path.join(folder, name), encoding="utf-8") as f:
                        if lifecycle_status(f.read(), KNOWN) in KNOWN:
                            return True
                except (OSError, UnicodeDecodeError):
                    pass
    return False


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "It looks at the top of the git repository holding the session folder "
            "($CLAUDE_PROJECT_DIR, or the current directory if that is unset), or, when that is in "
            "no repository, there and in each git repository directly inside it (docs/adrs/0046). "
            "Output: nothing, or a SessionStart JSON object on stdout whose additionalContext "
            "holds a pointer to the lifecycle page and any warning about the Python version, which also goes in "
            "systemMessage. Exit code: always 0, so a session never fails to start because of "
            "this hook."
        ),
    )
    parser.parse_args(argv)
    warning = version_warning()
    parts = [warning] if warning else []
    if any(uses_lifecycle(folder) for folder in repository.session_folders()) and os.path.isfile(MAP):
        parts.append(POINTER.format(path=MAP))
    if not parts:
        return 0
    out = {"hookSpecificOutput": {"hookEventName": "SessionStart",
                                  "additionalContext": "\n\n".join(parts)}}
    if warning:
        out["systemMessage"] = warning
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
