git tag before-model
python3 - <<'PY'
p = "docs/domain.md"
s = open(p).read()
s = s.replace("class Slot {", "class Opening {").replace('--> "1" Slot : takes', '--> "1" Opening : takes')
s = s.replace("### Slot\n", "### Opening\n").replace("- **Avoid:** window.", "- **Avoid:** window, slot.")
s = s.replace("one slot for one bike", "one opening for one bike").replace("a slot, which exists", "an opening, which exists")
s = s.replace("which takes a slot", "which takes an opening")
open(p, "w").write(s)
PY
git add -A
GIT_COMMITTER_DATE="2026-10-15T12:00:00Z" GIT_AUTHOR_DATE="2026-10-15T12:00:00Z" git commit -q -m "Call slots openings"
