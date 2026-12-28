#!/usr/bin/env python3
"""The exact model versions this release of the plugin supports (docs/adrs/0075, 0077).

`OPUS` is the version for the person's session and for the two agents that try out the built product;
`SONNET` is the version for every other agent and for the model that grades the evals. This list is
the only place that decides them: test_models.py checks that every agent's definition, the README
and the eval commands name the same versions. Change it only together with a full eval run on the
new versions.

This module has no command; the hooks and tests import it.
"""

import os
import re

OPUS = "claude-opus-5-6"
SONNET = "claude-sonnet-5-6"
FAMILY = re.compile(r"(opus|sonnet|haiku|fable)((?:-\d{1,3}(?!\d))*)")


def version(model):
    """The family and version in a model's name, such as "opus-5-6", however the name is spelled
    around them: a cloud provider's prefix, a date or a suffix such as "[1m]". None without one."""
    found = FAMILY.search(str(model).lower())
    return found.group(0) if found else None


def same(model, supported):
    """Whether `model` is the supported version, or any version of it when that is an alias."""
    ours, theirs = version(supported), version(model)
    if ours is None or theirs is None:
        return False
    return theirs == ours or ("-" not in ours and theirs.split("-")[0] == ours)


def plain(model):
    """A model's name for people, such as "Opus 5.6"."""
    family, _, number = (version(model) or str(model)).partition("-")
    return " ".join(part for part in (family.capitalize(), number.replace("-", ".")) if part)


def agent_model(folder, name):
    """The model that the definition of the agent `name` in `folder` names, or None."""
    if not re.match(r"^[\w-]+$", str(name)):
        return None
    try:
        with open(os.path.join(folder, name + ".md"), encoding="utf-8") as handle:
            found = re.search(r"\A---\n(?:.*\n)*?model:[ \t]*(\S+)[ \t]*\n(?:.*\n)*?---\n", handle.read())
    except (OSError, UnicodeDecodeError):
        return None
    return found.group(1) if found else None
