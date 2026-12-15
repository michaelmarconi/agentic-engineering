"""Keep short notes in a file, and list the ones left untouched for a number of days."""

import json
import os
import sys
import time

DAY = 24 * 60 * 60


def load(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main(argv):
    path = os.environ.get("NOTES_FILE", os.path.expanduser("~/.notes.json"))
    notes = load(path)
    if argv[:1] == ["add"]:
        notes.append({"text": " ".join(argv[1:]), "added": time.time()})
        with open(path, "w", encoding="utf-8") as f:
            json.dump(notes, f)
        return 0
    if argv[:1] == ["stale"]:
        days = int(argv[argv.index("--days") + 1]) if "--days" in argv else 30
        for note in notes:
            if time.time() - note["added"] > days * DAY:
                print(note["text"])
        return 0
    print("usage: notes add <text> | notes stale [--days N]", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
