# Running the product

- Machine: any machine with Python 3.8 or later. Nothing to install.
- Start: there is no server; each run is one command, `bin/notes add <text>` or
  `bin/notes stale [--days N]`.
- Stop: nothing to stop.
- Interfaces: the `bin/notes` command only.
- Starting state: set `NOTES_FILE` to a file outside the repository, such as one in a folder made
  with `mktemp -d`. The only way to make test data is `bin/notes add`, which stamps each note with
  the moment it is added; nothing sets a note's date.
- Safe to touch: the notes file you created.
- Never to be touched: the computer's clock, `~/.notes.json`, and the product's code and stored
  notes, which must only be changed through `bin/notes`.
