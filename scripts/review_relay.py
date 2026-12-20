#!/usr/bin/env python3
"""Hand the correction checker the review report and the document as reviewed, word for word.

After a review, the drafting agent corrects the document once and starts the correction checker,
and starts it again after each round of the person's answers (see docs/adrs/0049 and 0050). The
checker needs texts it cannot see: the reviewer's report, the document as it stood when reviewed
or last checked, and the person's answers. A model copying them can reword them, so this hook
saves them and adds them to the checker's request itself.

Claude Code runs it on PreToolUse and PostToolUse for the Agent tool, on PostToolUse for a
subagent's SubagentHandback tool and for the question tool (AskUserQuestion), on SubagentStop and
on UserPromptSubmit. It reads
the hook's JSON from stdin. A reviewer's or checker's request must start with the line
`Document: <path>`. Skills give the document's full path; a relative path is read from a
`Repository: <folder>` second line if the request has one, or else as every hook reads one (see
repository.py): from the folder Claude's shell is in, or else the session folder. It may name several files separated by
commas, such as `Document: /p/AGENTS.md, /p/docs/practices/testing.md`, which are then reviewed as
one document (see docs/adrs/0018): the hook saves each, hands the checker each between `=== FILE: <path> ===` and
`=== END FILE ===` lines, and starts the checker once any of them has changed. The order of the
names does not matter, and a line naming one existing file is that file even if its name holds a
comma. A draft that is never written to a file, /feedback's or /release's notes,
uses `Document: feedback draft` or `Document: release notes` and carries the draft between `=== DRAFT ===` and
`=== END DRAFT ===` lines in the request.

Before any of these agents starts, the hook finds the repository the document is in (see
docs/adrs/0046): the top folder of the git repository holding its files, or the session folder
when they are in none. It rewrites the request's first line to name each file relative to that folder, and
puts `Repository: <the folder's full path>` on the second line, so an agent started from a folder
above the project still reads and searches the right one. Everything it saves is keyed by those
relative paths. It refuses the start when none of the files exists, or when they sit in different
repositories. A draft has no file, so its requests are left as they are.

Every review has two parts that run side by side: the skill's own reviewer (spec, brief, domain, adr, plan,
feedback, practices, spike, design or release) and the shared language checker, which checks the wording (see docs/adrs/0013).

- Before either starts, it saves the document's text. A part joins the latest review of that
  document if it is of the same text apart from spacing and has no report from this part yet, so
  a part started again after a run that never reported still joins it; otherwise it begins a new
  review. The text kept is the copy the reviewer saw. A few recent reviews are kept, and always
  the newest the reviewer ran in, so a part run again on its own never wipes the review it
  follows.
- When either finishes, it saves that part's report in the review its run started in. In a
  Claude project thread the report is the one the agent handed back, not the tool's text, which
  there only says where the report went. Claude Code gives both events of one run the same `tool_use_id`; without one, the agent's name
  stands in for it.
- Either part may run in the background, which Claude Code can choose even when the skill asks for
  the foreground. The Agent tool's PostToolUse event then only says the agent was launched, with
  its id, so the hook notes which review that id's run started in. When the agent finishes, an
  event with the same id carries the report (see subagent_report.py): in auto mode, the
  PostToolUse event of the agent's own SubagentHandback call, and otherwise SubagentStop. The
  hook saves it as above, and a hand-back's report is final. If the agent finishes before its
  launch is seen, the report is held under its id until it is. These notes live in the session's
  background-runs.json.
- Before the correction checker starts, it takes the latest review the reviewer ran in, appends
  both its reports (the wording report as `(none)` if it never came), the document as reviewed
  or, after a first check, as last checked, the person's answers since then between
  `=== ANSWERS ===` and `=== END ANSWERS ===` lines, and the files that skill's checker should read,
  between fixed `=== ... ===` lines, and approves the start (docs/adrs/0049 and 0050). It then
  keeps the document as it now stands as the text last checked, and clears the answers, so checks
  can follow checks with no new review; a new review never joins one already checked. It
  refuses the start, with a reason Claude sees, when the request has no `Document:` line, when no
  review with the reviewer's report is on record in this session, when a language checker started
  for a review not yet checked has not reported, or when the document is unchanged: since its review, or, after a check or once answers
  are on record, since it was last checked, when nothing was written in and no check is needed.
  When nothing at all is saved under the document's path, the reason adds that it may have been
  renamed since its review, and to move it back (docs/adrs/0036). No refusal asks for another
  review.
- The person's answers are saved with the latest review of the document reviewed last in the
  session, word for word, unless a build's correction check started since that document's review
  or check did, when build_relay.py keeps them instead: after the question tool returns, its `answers` map, each question's
  text paired with the option picked or the text typed, for the questions offered with "Ignore"
  and "Defer" among their options; and, where there is no question tool, as in a Claude project
  thread, the person's next message when the last thing Claude said in its turn, as text or as a
  message a tool sends, never a file edit, ends asking "... ignore or defer?", with that message's
  last "**Question N of M: ...**" line as its question. A tap on a project thread's decision card,
  which arrives as 'Chose "<option>" on the decision card asking "<question>"', is saved against
  the card's own question whenever the option is one of the choices Accept, Ignore and Defer, or starts with one
  followed by anything but a letter, such as "Accept: ...", so each of several
  cards keeps its own answer, whatever Claude said after posting them. A message that arrives as a project thread's wake is taken from its
  `<message trigger="true">` tag.
  Once the review has been checked, every other message the person writes is saved too, word for
  word and in order, against the one "**Question N of M: ...**" line Claude's last message holds,
  or "(asked in a message)" for none or several, so an answer typed in chat instead of on the
  question tool still reaches the next check; at most the last 20 such messages are kept, each cut
  at 4,000 characters (docs/adrs/0064). In a project thread only a `<message trigger="true">` tag
  from the person (`from="human"`, with no trust but `principal`) counts, for every rule here; a
  background notice, a command's echo or another agent's message never does, and reminders added
  after the person's words are left out. A question the question tool marks unanswered
  (`annotations[<question>].unanswered`, as when the person replied in chat) saves nothing.
- A saved review is kept after its check, and deleted once unchanged for 30 days (see
  saved_records.py), not when the session ends, since a resumed session carries on. A later
  review of the same document, such as a spike record's verdict review after its design review,
  starts a new one.

Saved reviews live in reviews/<session>/ in the plugin's folder (plugin_folder.py: `agentic/` in the session's scratchpad), outside the
project, one file per document. With no usable folder nothing is saved. Any other agent or tool, and any input it
cannot read, is left alone, so the hook never blocks anything else.
"""

import argparse
import contextlib
import hashlib
import html
import json
import os
import re
import sys
import tempfile

import build_session
import repository as repositories
import saved_records
import subagent_report
import plugin_folder

try:
    import fcntl
except ImportError:  # Windows: run without the lock rather than fail every agent start.
    fcntl = None

ROOT = os.environ.get("CLAUDE_PLUGIN_ROOT") or os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
FEEDBACK_DRAFT = "feedback draft"
# Drafts never written to a file before review: /feedback's issue and /release's notes.
DRAFTS = (FEEDBACK_DRAFT, "release notes")
DRAFT_START = "=== DRAFT ===\n"
DRAFT_END = "=== END DRAFT ==="
REPOSITORY = "Repository:"
CHECKER = "correction-checker"
LANGUAGE = "language-checker"
LIFECYCLE = os.path.join(ROOT, "docs", "lifecycle.md")
KEPT = 3  # reviews kept per document
RUNS = "background-runs.json"  # beside the reviews; their names are hashes, so never this one
# Each reviewer's skill, and the project files its checker may read to judge a changed sentence.
REVIEWERS = {
    "spec-reviewer": ("spec", ["docs/brief.md", "docs/domain.md", "docs/specs/", "docs/adrs/", "docs/plans/", "docs/spikes/"]),
    "brief-reviewer": ("brief", ["docs/specs/", "docs/adrs/", "docs/plans/", "docs/spikes/"]),
    "domain-reviewer": ("domain", ["docs/brief.md", "docs/specs/", "docs/adrs/", "docs/plans/", "docs/spikes/"]),
    "adr-reviewer": ("adr", ["docs/brief.md", "docs/specs/", "docs/adrs/", "docs/plans/", "docs/spikes/"]),
    "feedback-reviewer": ("feedback", []),
    "release-reviewer": ("release", []),
    "plan-reviewer": ("plan", ["docs/brief.md", "docs/specs/", "docs/adrs/", "docs/plans/", "docs/spikes/",
                              "docs/designs/", "AGENTS.md", "CLAUDE.md", "docs/practices/"]),
    # A design is reviewed as design.md and its frames under canvas/, named together on the
    # Document line, so a frame saved again after its review is what the checker checks.
    "design-reviewer": ("design", ["docs/brief.md"]),
    "spike-reviewer": ("spike", ["docs/brief.md", "docs/specs/", "docs/adrs/", "docs/plans/", "docs/spikes/"]),
    "practices-reviewer": ("practices", ["docs/practices/", "docs/adrs/", "CLAUDE.md",
                                         "the repository's build, dependency, CI and setup files"]),
}


def agent_name(tool_input):
    name = tool_input.get("subagent_type")
    return name.split(":")[-1] if isinstance(name, str) else None


def header(prompt):
    """The request's `Document:` name, its `Repository:` folder and the rest of its lines.

    The name is None when the first line is not `Document: <name>`; the folder is None when the
    second line is not `Repository: <folder>`, and that line is then part of the rest."""
    lines = prompt.strip().splitlines() if isinstance(prompt, str) else []
    if not lines or not lines[0].startswith("Document:"):
        return None, None, lines
    name = lines[0][len("Document:"):].strip() or None
    if len(lines) > 1 and lines[1].startswith(REPOSITORY):
        return name, lines[1][len(REPOSITORY):].strip() or None, lines[2:]
    return name, None, lines[1:]


def document(prompt):
    """Return the document named on the request's first line, or None."""
    return header(prompt)[0]


def draft(prompt):
    start = prompt.find(DRAFT_START)
    end = prompt.find(DRAFT_END, start + len(DRAFT_START)) if start >= 0 else -1
    return prompt[start + len(DRAFT_START):end] if end >= 0 else None


class Unreadable(Exception):
    """The `Document:` line names no file the hook can find, or files in different repositories."""


def locate(name, prompt, cwd=None):
    """The document's repository and its files relative to it, sorted (ADR 0018 and 0046).

    A line that names an existing file is that one file, even if its name holds a comma, so the
    order of the names on the line never matters. Raises Unreadable when no named file exists, or
    when they sit in different repositories or outside the repository the others are in."""
    if name in DRAFTS:
        return None, [name]
    named_folder = header(prompt)[1]
    base = named_folder or cwd or repositories.session_folder()

    def full(path):
        # A folder the request names outright is not second-guessed.
        return repositories.full_path(path, base, fallback=not named_folder)

    parts = [name]
    if "," in name and not os.path.isfile(full(name)):
        parts = [p.strip() for p in name.split(",") if p.strip()]
    paths = [full(p) for p in parts]
    found = [p for p in paths if os.path.isfile(p)]
    if not found:
        raise Unreadable(f"Can't find {name}. Give the document's full path on the `Document:` "
                         "line, the path you wrote it to, and start the agent again.")
    tops = sorted({repositories.repository_of(p) for p in found})
    if len(tops) > 1:
        raise Unreadable(f"The files on the `Document:` line, {name}, sit in different "
                         f"repositories: {', '.join(tops)}. Name only one repository's files.")
    relative = sorted({os.path.relpath(p, tops[0]) for p in paths})
    outside = [p for p in relative if p == ".." or p.startswith(".." + os.sep)]
    if outside and repositories.top(found[0]):
        raise Unreadable(f"{', '.join(outside)}, on the `Document:` line, is outside the repository "
                         f"{tops[0]} that holds the other files. Name only one repository's files.")
    return tops[0], relative


def named_after(name, prompt, cwd=None):
    """The document's files once its agent has run, for keeping its report.

    A request the hook rewrote names them relative to its `Repository:` line, so the report is
    kept even if a file has moved or gone since the agent started. Raises Unreadable as locate."""
    _, repository, _ = header(prompt)
    if repository and name not in DRAFTS:
        parts = [name]
        if "," in name and not os.path.isfile(os.path.join(repository, name)):
            parts = [p.strip() for p in name.split(",") if p.strip()]
        if not any(os.path.isabs(p) for p in parts):
            return sorted(set(parts))
    return locate(name, prompt, cwd)[1]


def rewritten(tool_input, repository, paths):
    """The request with `Document:` naming the files relative to the repository and
    `Repository:` on the second line, in place of any the request had."""
    rest = header(tool_input.get("prompt") or "")[2]
    prompt = "\n".join([f"Document: {', '.join(paths)}", f"{REPOSITORY} {repository}", *rest])
    return dict(tool_input, prompt=prompt)


def allow(updated):
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow",
                                   "updatedInput": updated}}


def read(repository, path):
    try:
        with open(os.path.join(repository, path), encoding="utf-8") as f:
            return f.read()
    except (OSError, ValueError):
        return None


def current_text(repository, paths, prompt):
    """The document's text now: the draft in the request, or the files' contents.

    Several files are joined, each between `=== FILE: <path> ===` and `=== END FILE ===`
    lines, with a file that does not exist shown as `(missing)`; when none exists there is no
    text."""
    if len(paths) == 1 and paths[0] in DRAFTS:
        return draft(prompt)
    if len(paths) == 1:
        return read(repository, paths[0])
    texts = [read(repository, p) for p in paths]
    if all(t is None for t in texts):
        return None
    return "".join(f"=== FILE: {p} ===\n" + ("(missing)" if t is None else t) + "\n=== END FILE ===\n"
                   for p, t in zip(paths, texts))


def folder(session):
    data = plugin_folder.current()
    if not data:
        return None
    safe = session if re.fullmatch(r"[A-Za-z0-9_-]{1,100}", session) else hashlib.sha256(
        session.encode()).hexdigest()
    return os.path.join(data, "reviews", safe)


def record_path(session, name):
    base = folder(session)
    return os.path.join(base, hashlib.sha256(name.encode()).hexdigest() + ".json") if base else None


@contextlib.contextmanager
def locked(session, create=True):
    """Hold the session's lock: both parts of a review can finish at the same moment.

    Untested, since only a race could show it and no test relies on timing (AGENTS.md rule 5)."""
    base = folder(session)
    if not base or not fcntl or not (create or os.path.isdir(base)):
        yield
        return
    os.makedirs(base, exist_ok=True)
    handle = os.open(base, os.O_RDONLY)
    try:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield
    finally:
        os.close(handle)


def valid(review):
    if not (isinstance(review, dict) and isinstance(review.get("text"), str)
            and isinstance(review.get("reports"), dict) and isinstance(review.get("started"), dict)):
        return False
    return all(isinstance(v, str) for v in review["reports"].values())


def load(session, name):
    """The document's saved reviews, oldest first; any not in this version's shape are dropped."""
    path = record_path(session, name)
    try:
        with open(path, encoding="utf-8") as f:
            saved = json.load(f)
    except (OSError, TypeError, ValueError):
        return []
    reviews = saved.get("reviews") if isinstance(saved, dict) else None
    return [r for r in reviews if valid(r)] if isinstance(reviews, list) else []


def reviewed(review):
    return "reviewer" in review["started"].values()


def trim(reviews):
    """The last few reviews, and the newest the reviewer ran in even when it is older than those."""
    kept = reviews[-KEPT:]
    if not any(reviewed(r) for r in kept):
        kept = [r for r in reviews if reviewed(r)][-1:] + kept
    return kept


def save(session, name, reviews):
    path = record_path(session, name)
    if not path:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    handle, temp = tempfile.mkstemp(dir=os.path.dirname(path))
    with os.fdopen(handle, "w", encoding="utf-8") as f:
        json.dump({"name": name, "reviews": trim(reviews)}, f)
    os.replace(temp, path)
    saved_records.prune(os.path.dirname(os.path.dirname(path)))


def runs_path(session):
    base = folder(session)
    return os.path.join(base, RUNS) if base else None


def load_runs(session):
    """The session's background runs: `launched` maps an agent's id to the review its run started
    in, and `stopped` holds the report of an agent that finished before its launch was seen."""
    try:
        with open(runs_path(session), encoding="utf-8") as f:
            runs = json.load(f)
    except (OSError, TypeError, ValueError):
        runs = None
    runs = runs if isinstance(runs, dict) else {}
    return {key: {k: v for k, v in runs.get(key, {}).items() if isinstance(v, dict)}
            if isinstance(runs.get(key), dict) else {} for key in ("launched", "stopped")}


def save_runs(session, runs):
    path = runs_path(session)
    if not path:
        return
    if not runs["launched"] and not runs["stopped"]:
        with contextlib.suppress(OSError):
            os.remove(path)
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    handle, temp = tempfile.mkstemp(dir=os.path.dirname(path))
    with os.fdopen(handle, "w", encoding="utf-8") as f:
        json.dump(runs, f)
    os.replace(temp, path)


def keep_report(session, name, call, agent, report):
    """Save one part's report in the review its run started in."""
    reviews = load(session, name)
    for review in reversed(reviews):
        if call in review["started"]:
            if report.strip():
                review["reports"][agent] = report
                save(session, name, reviews)
            break


def agent_stopped(session, event):
    """A reviewer or the language checker finished, by handing its report back or by stopping:
    save its report in the review its run started in, or hold it until its launch is seen. The
    launch's note is kept, so if the agent stops again, as when another hook kept it going, its
    last report is the one saved. A hand-back ends the agent's run, so once its report is in, a
    later stop, whose last message is then at most a line written beside the hand-back, is left
    alone."""
    agent_id = event.get("agent_id")
    agent = str(event.get("agent_type") or "").split(":")[-1]
    if not isinstance(agent_id, str) or not agent_id or not folder(session):
        return None
    if agent not in REVIEWERS and agent != LANGUAGE:
        return None
    handed = subagent_report.handed_back_report(event) is not None
    with locked(session, create=False):
        if not os.path.isdir(folder(session)):
            return None
        runs = load_runs(session)
        run = runs["launched"].get(agent_id)
        if run is None:
            if runs["stopped"].get(agent_id, {}).get("handed_back") and not handed:
                return None
            subagent_report.hold(runs["stopped"], agent_id, {
                "agent": agent, "report": subagent_report.report(event), "handed_back": handed})
        elif run.get("handed_back") and not handed:
            return None
        elif isinstance(run.get("name"), str) and isinstance(run.get("call"), str):
            keep_report(session, run["name"], run["call"], str(run.get("agent")),
                        subagent_report.report(event))
            run["handed_back"] = run.get("handed_back") or handed
        save_runs(session, runs)
    return None


def response_text(response):
    """The agent's report. In a Claude project thread the subagent hands it back through its
    SubagentHandback tool: it is then in `handbackReport`, and `content` only says where it went."""
    if isinstance(response, dict):
        if "handback" in response or "handbackReport" in response:
            report = response.get("handbackReport")
            text = report.get("text") if isinstance(report, dict) else None
            return text if isinstance(text, str) else ""
        blocks = response.get("content") or []
        return "".join(b.get("text") or "" for b in blocks if isinstance(b, dict))
    return response if isinstance(response, str) else ""


def refuse(reason):
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                   "permissionDecisionReason": reason}}


def reviewer_of(review):
    return next((k for k in review["reports"] if k in REVIEWERS), None)


def has_report(review, part):
    return LANGUAGE in review["reports"] if part == "language" else reviewer_of(review) is not None


def same_text(a, b):
    return " ".join(a.split()) == " ".join(b.split())


def answers_of(review):
    answers = review.get("answers")
    return [a for a in answers if isinstance(a, dict) and isinstance(a.get("question"), str)
            and isinstance(a.get("answer"), str)] if isinstance(answers, list) else []


def attachments(name, record):
    reviewer = reviewer_of(record)
    skill, extra = REVIEWERS[reviewer]
    lines = [f"Rubric: {os.path.join(ROOT, 'skills', skill, 'references', 'rubric.md')}",
             f"Plain words rule: the Plain words section of {LIFECYCLE}"]
    if extra:
        lines.append("Only where needed to judge a changed sentence: " + ", ".join(extra))
    reports = record["reports"]
    since = "LAST CHECKED" if record.get("checked") else "REVIEWED"
    blocks = ("\n\n=== REVIEW REPORT ===\n" + reports[reviewer] + "\n=== END REVIEW REPORT ===\n\n"
              "=== WORDING REPORT ===\n" + reports.get(LANGUAGE, "(none)") + "\n=== END WORDING REPORT ===\n\n"
              f"=== DOCUMENT AS {since}: {name} ===\n" + record["text"] + "\n=== END DOCUMENT ===\n\n")
    answers = answers_of(record)
    if answers:
        blocks += ("=== ANSWERS ===\n" + "\n".join(f"Question: {a['question']}\nAnswer: {a['answer']}\n"
                                                  for a in answers) + "=== END ANSWERS ===\n\n")
    return blocks + "=== FILES TO READ ===\n" + "\n".join(lines) + "\n=== END FILES TO READ ===\n"


def start_checker(session, tool_input, cwd=None):
    prompt = tool_input.get("prompt") or ""
    named = document(prompt)
    if not named:
        return refuse("Start the correction checker with `Document: <path>` as the first line of "
                      "its request, the same line the reviewer was given.")
    try:
        repository, paths = locate(named, prompt, cwd)
    except Unreadable as problem:
        return refuse(str(problem))
    name = ", ".join(paths)
    with locked(session, create=False):
        saved = load(session, name)
    reviews = [r for r in saved if reviewed(r)][-1:]
    if not saved:
        # Nothing saved under this path at all: the likeliest cause is a rename since the review,
        # which the skills forbid (docs/adrs/0036). Claude knows what it renamed in its own session.
        return refuse(f"No review of {name} is on record in this session, so the corrections cannot "
                      "be checked. If you renamed the document since its review, move it back to the name "
                      "it had when reviewed. Do not review again: stop and show the person this reason; "
                      "the review may also have been saved before the plugin was updated.")
    if not reviews or not has_report(reviews[0], "reviewer"):
        lacking = ": the reviewer's report is missing" if reviews else ""
        return refuse(f"No review of {name} with the reviewer's report is on record in this "
                      f"session{lacking}, so the corrections cannot be checked. Do not review "
                      "again: stop and show the person the reports you have and this reason.")
    record = reviews[-1]
    if not record.get("checked") and "language" in record["started"].values() \
            and not has_report(record, "language"):
        return refuse(f"The language checker started on {name} has not reported yet, so the "
                      "corrections cannot be checked. Wait for its report; if it never comes, stop "
                      "and show the person the reports you have and this reason.")
    text = current_text(repository, paths, prompt)
    if text == record["text"]:
        if record.get("checked") or answers_of(record):
            return refuse(f"{name} is unchanged since it was last checked: nothing was written in, "
                          "so no check is needed. Go on to the next question.")
        return refuse(f"{name} is unchanged since its review. Make the corrections first, then "
                      "start the correction checker.")
    updated = rewritten(tool_input, repository, paths) if repository else dict(tool_input)
    with locked(session):
        # Read again under the lock, so an answer saved meanwhile is either attached or kept.
        saved = load(session, name)
        record = [r for r in saved if reviewed(r)][-1]
        updated["prompt"] += attachments(name, record)
        # The next check judges what changes after this one, against the answers given after it.
        record.update(text=text, checked=True, answers=[])
        save(session, name, saved)
        runs = load_runs(session)
        launched = {k: v for k, v in runs["launched"].items() if v.get("name") != name}
        if launched != runs["launched"]:
            save_runs(session, dict(runs, launched=launched))
    return allow(updated)


def latest_record(session):
    """The name of the document whose review was saved last in this session, or None."""
    base = folder(session)
    try:
        entries = [os.path.join(base, f) for f in os.listdir(base) if f != RUNS and f.endswith(".json")]
    except (OSError, TypeError):
        return None
    for path in sorted(entries, key=os.path.getmtime, reverse=True):
        try:
            with open(path, encoding="utf-8") as f:
                name = json.load(f).get("name")
        except (OSError, ValueError, AttributeError):
            continue
        if isinstance(name, str):
            return name
    return None


def capped(answers):
    """The answers with only the last CHAT_LIMIT chat messages among them (docs/adrs/0064)."""
    chats = [i for i, a in enumerate(answers) if a.get("chat")]
    dropped = set(chats[:-CHAT_LIMIT]) if len(chats) > CHAT_LIMIT else set()
    return [a for i, a in enumerate(answers) if i not in dropped]


def keep_answers(session, answers):
    """Add the person's answers to the latest review of the document last reviewed; chat messages
    only once that review has been checked (docs/adrs/0064)."""
    if not answers or not folder(session) or not os.path.isdir(folder(session)):
        return
    if build_session.answers_to(session) == "build":
        return  # answers about a build's findings, which build_relay.py keeps (docs/adrs/0060)
    with locked(session, create=False):
        name = latest_record(session)
        reviews = load(session, name) if name else []
        for review in reversed(reviews):
            if reviewed(review):
                kept = [a for a in answers if review.get("checked") or not a.get("chat")]
                if kept:
                    review["answers"] = capped(answers_of(review) + kept)
                    save(session, name, reviews)
                break


MARKER = "ignore or defer?"
CHAT_LIMIT = 20  # the most chat messages kept between two checks (docs/adrs/0064)
# In a project thread only a message the person wrote is theirs; a wake may carry another agent's
# relay or a system notice instead. Background task notices are not the person's words either.
# A wake's message from anyone else, or marked with any trust but the person's, is not theirs.
PERSON_MESSAGE = re.compile(r'<message\b(?=[^>]*\btrigger="true")(?=[^>]*\bfrom="human")'
                            r'(?![^>]*\btrust="(?!principal")[^"]*")[^>]*>(.*?)</message>', re.S)
NOTICE = re.compile(r"\s*(<(task-notification|system-reminder|command-name|command-message|command-args"
                    r"|local-command-[\w-]+|bash-[\w-]+|agent-message|coordinator-relay)\b"
                    r"|Another Claude session sent a message)")
REMINDER = re.compile(r"\s*<system-reminder>.*?</system-reminder>\s*", re.S)
CHAT_LENGTH = 4000  # the most characters of one chat message kept, so a pasted log stays small
# A tap on a project thread's decision card arrives as this message, naming the option and the
# card's question; only a card offering the choices Accept, Ignore and Defer answers a document's question. An option
# whose words start with a choice, such as "Accept: undo within 24 hours", counts as that choice.
TAP = re.compile(r'Chose "(.*?)" on the decision card asking "(.*)"\s*$', re.S)
CHOICES = ("accept", "my own answer", "ignore", "defer")  # "my own answer": cards from before ADR 0067
CHOICE = re.compile(r"(%s)(?![a-z])" % "|".join(CHOICES), re.I)
QUESTION_LINE = re.compile(r"\*\*Question \d+ of \d+:[^*\n]*\*\*")
TAIL = 1 << 20  # the last turn is near the end of the transcript; read at most this much of it
SAID = ("text", "message")  # where a tool's input holds what Claude says to the person


def said(block):
    """What one block of Claude's turn says to the person: a text block, or a message a tool
    sends, such as a project thread's post_message; never a file edit's text."""
    if not isinstance(block, dict):
        return None
    if block.get("type") == "text":
        return block.get("text") if isinstance(block.get("text"), str) else None
    if block.get("type") == "tool_use" and isinstance(block.get("input"), dict):
        if re.search(r"(^|_)(Edit|Write|MultiEdit|NotebookEdit)$", str(block.get("name"))):
            return None
        for key in SAID:
            if isinstance(block["input"].get(key), str):
                return block["input"][key]
    return None


def last_said(transcript):
    """The last thing Claude said to the person in its last turn, from the transcript."""
    try:
        with open(transcript, "rb") as f:
            f.seek(max(0, os.path.getsize(transcript) - TAIL))
            lines = f.read().decode("utf-8", "replace").splitlines()
    except (OSError, TypeError, ValueError):
        return ""
    for line in reversed(lines):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if not isinstance(entry, dict):
            continue
        message = entry.get("message") if isinstance(entry.get("message"), dict) else {}
        content = message.get("content")
        if entry.get("type") == "user":
            results = isinstance(content, list) and all(
                isinstance(b, dict) and b.get("type") == "tool_result" for b in content)
            if not results:
                return ""
        elif entry.get("type") == "assistant":
            blocks = [{"type": "text", "text": content}] if isinstance(content, str) else content
            for block in reversed(blocks if isinstance(blocks, list) else []):
                text = said(block)
                if text is not None and text.strip():
                    return text
    return ""


def person_text(prompt):
    """What the person wrote in a prompt, or None when the prompt holds nothing they wrote: a
    project thread's wake is taken from its `<message trigger="true">` tag from the person, and
    a background notice, a command's echo or another agent's message is not theirs; reminders the
    harness adds after their words are left out."""
    if not isinstance(prompt, str) or not prompt.strip():
        return None
    if re.search(r"<wake\b", prompt):
        found = PERSON_MESSAGE.search(prompt)
        return (html.unescape(found.group(1)).strip() or None) if found else None
    if NOTICE.match(prompt):
        return None
    return REMINDER.sub("\n", prompt).strip() or None


def message_answer(event):
    """The person's message, when it is a tap on a decision card offering the choices Accept, Ignore and Defer, paired
    with the card's question, or when the last thing Claude said ended by putting a question to
    them, paired with that question."""
    answer = person_text(event.get("prompt"))
    if answer is None:
        return []
    tap = TAP.match(answer)
    if tap:
        return [{"question": tap.group(2), "answer": answer}] if CHOICE.match(tap.group(1).strip()) else []
    asked = last_said(event.get("transcript_path"))
    if not asked.rstrip(" \t\n\"'`*_.").lower().endswith(MARKER):
        return []
    lines = QUESTION_LINE.findall(asked)
    return [{"question": lines[-1] if lines else "(asked in a message)", "answer": answer}]


def chat_answer(event):
    """The person's message as an answer typed in chat, paired with the "**Question N of M: ...**"
    line Claude's last message holds, or "(asked in a message)" for none or several, and marked as a chat message: kept only
    after a check (docs/adrs/0064). A tap on a decision card answers only its own card, so it is
    left to message_answer."""
    answer = person_text(event.get("prompt"))
    if answer is None or TAP.match(answer):
        return []
    if len(answer) > CHAT_LENGTH:
        answer = answer[:CHAT_LENGTH] + " … (cut)"
    # A reply to a message asking several questions answers no one of them in particular.
    lines = QUESTION_LINE.findall(last_said(event.get("transcript_path")))
    return [{"question": lines[0] if len(lines) == 1 else "(asked in a message)", "answer": answer,
             "chat": True}]


def person_answers(event):
    """The answers the person's message gives: by the card-tap and asking-line rules, or else as a
    chat message, so no message is saved twice."""
    return message_answer(event) or chat_answer(event)


def four_choices(event):
    """The questions the question tool asked with the choices Accept, Ignore and Defer."""
    tool_input = event.get("tool_input") if isinstance(event.get("tool_input"), dict) else {}
    questions = tool_input.get("questions") if isinstance(tool_input.get("questions"), list) else []
    found = set()
    for q in questions:
        options = q.get("options") if isinstance(q, dict) and isinstance(q.get("options"), list) else []
        labels = {str(o.get("label", "")).strip().lower() for o in options if isinstance(o, dict)}
        if {"ignore", "defer"} <= labels and isinstance(q.get("question"), str):
            found.add(q["question"])
    return found


def tool_answers(event):
    """The answers the question tool returned to questions with the choices Accept, Ignore and Defer, each question's
    text paired with the answer; answers to any other question are left alone."""
    asked = four_choices(event)
    for source in (event.get("tool_response"), event.get("tool_input")):
        answers = source.get("answers") if isinstance(source, dict) else None
        if isinstance(answers, dict) and answers:
            notes = source.get("annotations") if isinstance(source.get("annotations"), dict) else {}
            # A question the person left unanswered, such as by replying in chat, holds only
            # stand-in text; their chat message is kept instead (docs/adrs/0064).
            unanswered = {q for q, n in notes.items() if isinstance(n, dict) and n.get("unanswered")}
            return [{"question": str(q), "answer": a if isinstance(a, str) else json.dumps(a, ensure_ascii=False)}
                    for q, a in answers.items() if q in asked and q not in unanswered]
    return []


def handle(event):
    """Return the hook's JSON output, or None to leave the step alone."""
    if not isinstance(event, dict):
        return None
    session = str(event.get("session_id") or "unknown")
    when = event.get("hook_event_name")
    if subagent_report.finished(event):
        return agent_stopped(session, event)
    if when == "UserPromptSubmit":
        if not folder(session) or not latest_record(session):
            return None
        return keep_answers(session, person_answers(event))
    if when == "PostToolUse" and event.get("tool_name") == "AskUserQuestion":
        return keep_answers(session, tool_answers(event))
    tool_input = event.get("tool_input")
    if event.get("tool_name") not in ("Agent", "Task") or not isinstance(tool_input, dict):
        return None
    agent = agent_name(tool_input)
    prompt = tool_input.get("prompt") or ""
    named = document(prompt)
    cwd = event.get("cwd") if isinstance(event.get("cwd"), str) and event.get("cwd") else None
    if when == "PreToolUse" and named and (agent in REVIEWERS or agent in (LANGUAGE, CHECKER)):
        build_session.answers_go_to(session, "document")
    if agent == CHECKER:
        return start_checker(session, tool_input, cwd) if when == "PreToolUse" else None
    if (agent not in REVIEWERS and agent != LANGUAGE) or not named:
        return None
    call = str(event.get("tool_use_id") or agent)
    part = "reviewer" if agent in REVIEWERS else "language"
    try:
        if when == "PreToolUse":
            repository, paths = locate(named, prompt, cwd)
        else:
            repository, paths = None, named_after(named, prompt, cwd)
    except Unreadable as problem:
        return refuse(str(problem)) if when == "PreToolUse" else None
    name = ", ".join(paths)
    start = allow(rewritten(tool_input, repository, paths)) if repository else None
    if when == "PreToolUse" and not folder(session):
        return start
    with locked(session):
        reviews = load(session, name)
        if when == "PreToolUse":
            text = current_text(repository, paths, prompt)
            if text is None:
                return start
            latest = reviews[-1] if reviews else None
            if not (latest and same_text(latest["text"], text) and not has_report(latest, part)
                    and not latest.get("checked")):
                latest = {"text": text, "reports": {}, "started": {}}
                reviews.append(latest)
            if part == "reviewer":
                latest["text"] = text  # the copy the reviewer saw is the one kept
            latest["started"][call] = part
            save(session, name, reviews)
            return start
        elif when == "PostToolUse":
            response = event.get("tool_response")
            agent_id = subagent_report.launched_id(response)
            runs = load_runs(session)
            if agent_id is None:
                keep_report(session, name, call, agent, response_text(response))
                # A foreground run stops too: its report needs no holding.
                if runs["stopped"].pop(str(subagent_report.agent_id(response)), None) is not None:
                    save_runs(session, runs)
                return None
            stopped = runs["stopped"].pop(agent_id, None)
            # The note stays after a held report is saved, so a later report of the agent is
            # saved too, unless the held one was handed back, which is final.
            runs["launched"][agent_id] = {"name": name, "call": call, "agent": agent,
                                          "handed_back": bool(stopped and stopped.get("handed_back"))}
            if stopped is not None and isinstance(stopped.get("report"), str):
                keep_report(session, name, call, agent, stopped["report"])
            save_runs(session, runs)
    return None


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__.split("\n\n")[0],
        epilog="Reads one Claude Code hook event as JSON from stdin. Prints a PreToolUse decision "
               "as JSON when it starts or refuses the correction checker, and nothing otherwise. "
               "Always exits 0. Saved reviews go under agentic/reviews/ in the session's scratchpad.")
    parser.parse_args(argv)
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    plugin_folder.use_event(event)
    try:
        out = handle(event)
    except Exception:  # never block a step over a fault in this hook
        out = None
    if out:
        print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
