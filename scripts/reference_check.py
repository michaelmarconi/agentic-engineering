#!/usr/bin/env python3
"""Refuse a lifecycle document that links to anything but another lifecycle document or the web,
and a design that links to anything at all.

Claude Code runs this as a PreToolUse hook on Write, Edit and MultiEdit, from status_check.sh.
It reads the hook's JSON from stdin and, for the project's docs/brief.md, its docs/domain.md, a *.spec.md under its
docs/specs/, a *.md directly in its docs/adrs/, docs/plans/ or docs/spikes/, or the design.md of a
docs/designs/<subject>.design/ folder (the project
being the git repository holding the file, or the session folder when none does: docs/adrs/0046), works out what the file would contain after the edit. It reads every
inline link and image, `[text](target)` or `[text](<target>)`, every reference definition,
`[name]: target`, every autolink, `<scheme:target>`, and every HTML `href` and `src` value,
outside code spans and fenced code blocks, and refuses the edit if it adds a target that is:

- an address with a scheme other than `http`, `https` or `mailto`, such as `file:`;
- an absolute path, or one starting `~`;
- a relative path that leaves the project;
- a relative path to anything in the project, file or folder, code included, that is not a
  lifecycle document: the brief, the domain model, a spec, an ADR, a plan, a spike record or a
  design's design.md;
- a relative path to the domain model from any other document, since each states the concepts it
  relies on in its own words and so stays as it was accepted when the model changes, or from the
  domain model to any other lifecycle document (docs/adrs/0072);
- in an ADR, a relative path to an ADR under docs/adrs/ with no file of exactly that name, so
  that a link to an earlier ADR, such as `[ADR 0001](0001-example-subject.md)`, leads to it on
  every system, whatever its file names' case rules;
- in a design's design.md, any target at all, the web and its own headings included: a design depends on nothing
  outside its own folder (docs/adrs/0073), and names its files there as plain text.

These documents stand on their own (docs/adrs/0072): they link only to each other and to the
web, since anything else can change or vanish without them being edited, so what matters from it
is stated in their own words, and a code file is named as plain text. A `#heading` of the same document
or a web link starting `//` is not checked. Which lifecycle documents may refer to which is left to the reviewers, as are
references by title, paths written as plain text and reference definitions whose target is on
the next line. A target the
document already held before the edit is not refused again, so a document written before this
check, or a decided ADR that can no longer be edited, can still be edited as the lifecycle allows.
An edit that can't be matched against the file is left to status_check.py, which runs first; a
Write is checked even when the file it replaces can't be read.
"""

import argparse
import json
import os
import re
import sys
from urllib.parse import unquote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import doc_references  # noqa: E402
import repository  # noqa: E402
import status_check  # noqa: E402

WEB = ("http", "https", "mailto")
ANGLE = re.compile(r"!?\[(?:[^\]\\]|\\.)*\]\(\s*<([^>\n]*)>")
AUTOLINK = re.compile(r"<([A-Za-z][A-Za-z0-9+.-]{1,31}:[^<>\s]*)>")
MISSING_ADR = "is an ADR that does not exist in docs/adrs/"
TO_DOMAIN = "is the domain model"
FROM_DOMAIN = "is another lifecycle document"
LINKS_NOWHERE = "is a link, and a design links to nothing"
HTML = re.compile(r"""\b(?:href|src)\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.IGNORECASE)


is_brief = status_check.is_brief


def is_lifecycle_document(path):
    return (is_brief(path) or status_check.is_domain(path) or status_check.is_spec(path) or status_check.is_adr(path)
            or status_check.is_plan(path) or status_check.is_spike(path) or status_check.is_design(path))


def targets(line):
    """Every link target on a line outside code spans: Markdown links, images and reference
    definitions, `<target>` forms of them, autolinks, and HTML `href` and `src` values."""
    bare = doc_references.CODE_SPAN.sub("", line)
    found = [target for target in doc_references.targets(line) if not target.startswith("<")]
    found += [m.group(1) for m in ANGLE.finditer(bare)]
    found += [m.group(1) for m in AUTOLINK.finditer(bare)]
    found += [m.group(1) if m.group(1) is not None else m.group(2) for m in HTML.finditer(bare)]
    return found


def problems(source, text):
    """Each target in the text that may not be referred to, with why, in order of appearance."""
    found = {}
    for _, line in doc_references.prose_lines(text or ""):
        for target in targets(line):
            wrong = problem(source, target)
            if wrong:
                found.setdefault(target, wrong)
    return found


def exists_exactly(path):
    """True if the file exists under exactly this name, even where names ignore case."""
    folder, name = os.path.split(path)
    try:
        return name in os.listdir(folder) and os.path.isfile(path)
    except OSError:
        return False


def problem(source, target):
    """Why the target may not be referred to, or None if it may."""
    path = target.strip().partition("#")[0]
    if status_check.is_design(source):
        return LINKS_NOWHERE if target.strip() else None
    if not path or path.startswith("//"):
        return None
    scheme = doc_references.SCHEME.match(path)
    if scheme:
        if scheme.group(0)[:-1].lower() in WEB:
            return None
        return "is not a web link"
    path = unquote(path)
    if path.startswith(("/", "~", "\\")):
        return "is outside the repository"
    full = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(source)), path))
    # Counted from the document's own repository, so a link into a repository beside it leaves it.
    parts = os.path.relpath(repository.full_path(full), repository.repository_of(source)).split(os.sep)
    if parts[0] == os.pardir:
        return "is outside the repository"
    if path.endswith("/") or os.path.isdir(full) or not is_lifecycle_document(full):
        return "is not a lifecycle document"
    if status_check.is_domain(full) and not status_check.is_domain(source):
        return TO_DOMAIN
    if status_check.is_domain(source) and not status_check.is_domain(full):
        return FROM_DOMAIN
    if status_check.is_adr(source) and status_check.is_adr(full) and not exists_exactly(full):
        return MISSING_ADR
    return None


def check(payload):
    """Return the reason to refuse the tool call, or None to allow it."""
    tool_input = payload.get("tool_input") or {}
    path = tool_input.get("file_path", "")
    if not path:
        return None
    if is_brief(path):
        kind = "brief"
    elif status_check.is_domain(path):
        kind = "domain model"
    elif status_check.is_spec(path):
        kind = "spec"
    elif status_check.is_adr(path):
        kind = "ADR"
    elif status_check.is_plan(path):
        kind = "plan"
    elif status_check.is_spike(path):
        kind = "spike record"
    elif status_check.is_design(path):
        kind = "design"
    else:
        return None
    before = None
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                before = f.read()
        except (OSError, UnicodeDecodeError):
            if payload.get("tool_name") != "Write":
                return None
    after = status_check.after_edit(payload.get("tool_name"), tool_input, before)
    if after is None:
        return None
    old = problems(path, before)
    new = {target: wrong for target, wrong in problems(path, after).items() if target not in old}
    missing = [f"- `{target}` {wrong}" for target, wrong in new.items() if wrong == MISSING_ADR]
    domain = [f"- `{target}` {wrong}" for target, wrong in new.items() if wrong == TO_DOMAIN]
    from_domain = [f"- `{target}` {wrong}" for target, wrong in new.items() if wrong == FROM_DOMAIN]
    nowhere = [f"- `{target}` {wrong}" for target, wrong in new.items() if wrong == LINKS_NOWHERE]
    outside = [f"- `{target}` {wrong}" for target, wrong in new.items()
               if wrong not in (MISSING_ADR, TO_DOMAIN, FROM_DOMAIN, LINKS_NOWHERE)]
    reasons = []
    if nowhere:
        reasons.append(
            "A design stands on its own, so it links to nothing, not even the web or the canvas it was "
            "made on: anything outside its folder can change or vanish without the design being edited. "
            "Name its own files as plain text, such as `canvas/Main.dc.html`, and remove these links:\n"
            + "\n".join(nowhere)
        )
    if outside:
        reasons.append(
            f"The {kind} stands on its own, so it links only to other lifecycle documents and "
            "to the web. Anything else, such as code, another page under docs/, material handed over "
            "in the conversation or a file outside the repository, can change or vanish without the "
            f"{kind} being edited. State what matters from it in the {kind}'s own words, naming a "
            "code file as plain text if it must be named, remove these links and tell the person why:\n" + "\n".join(outside)
        )
    if domain:
        reasons.append(
            f"No document refers to the domain model: the {kind} states the concepts it relies on "
            "in its own words, so it stays as it was accepted when the model changes, and /domain "
            "lists the documents a change leaves disagreeing. Remove these links and say what "
            "matters from the model here instead:\n" + "\n".join(domain)
        )
    if from_domain:
        reasons.append(
            "The domain model links to no other lifecycle document: it names the product's concepts "
            "in its own words, so a change to a spec or another document never changes what it says. "
            "Remove these links and state what matters here instead:\n" + "\n".join(from_domain)
        )
    if missing:
        reasons.append(
            "These links lead to no file. List docs/adrs/ and link each ADR by its number to "
            "its file's exact name:\n"
            + "\n".join(missing)
        )
    if not reasons:
        return None
    return f"{status_check.document_name(path, kind)}: " + "\n\n".join(reasons)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Input: the PreToolUse hook JSON on stdin. Output: nothing when allowed; the reason "
            "on stderr when refused. Exit codes: 0 allows the edit (including when the input "
            "cannot be read); 2 refuses it, and Claude Code shows Claude the reason."
        ),
    )
    parser.parse_args(argv)
    try:
        payload = json.load(sys.stdin)
    except (ValueError, OSError):
        return 0
    reason = check(payload) if isinstance(payload, dict) else None
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
