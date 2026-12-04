#!/bin/sh
# A sweep branch's doc check, the measurable part (librarian, 2 Dec 2026).
# Usage: sweep-check.sh <repo> <base ref> <head commit> <out dir>
# For each .md file the branch changes: the words removed and added
# (words-only.py, LB-Q24 (a)), the counts of not/no/only/never before and
# after, the list-break check where MkDocs renders it (src and the playbook),
# and the style audit of the new page. The files land in <out dir>.
set -eu
repo=$1 base=$2 head=$3 out=$4
tools=$(dirname "$0")
# The playbook's venv, beside this folder; PY names another.
py=${PY:-$tools/../.venv/bin/python}
mkdir -p "$out"
mb=$(git -C "$repo" merge-base "$base" "$head")
echo "base $base = $(git -C "$repo" rev-parse "$base"); merge-base $mb"
if git -C "$repo" merge-base --is-ancestor "$base" "$head"; then
	echo "on base: yes"
else
	echo "on base: no; merge-tree:"
	git -C "$repo" merge-tree --write-tree "$base" "$head" >/dev/null && echo "  clean" || echo "  CONFLICT"
fi
git -C "$repo" diff --stat "$mb" "$head"
case $repo in *agentic_workflow*) mkdocs=no ;; *) mkdocs=yes ;; esac
git -C "$repo" diff --name-only "$mb" "$head" -- '*.md' | while read -r f; do
	key=$(echo "$f" | tr '/' '_')
	git -C "$repo" show "$mb:$f" > "$out/$key.old" 2>/dev/null || : > "$out/$key.old"
	git -C "$repo" show "$head:$f" > "$out/$key.new"
	echo "== $f"
	"$py" -I "$tools/words-only.py" "$out/$key.old" "$out/$key.new" > "$out/$key.words" && echo "  words: same" || \
		echo "  words: $(grep -c '^removed' "$out/$key.words") removed, $(grep -c '^added' "$out/$key.words") added kinds"
	grep '^removed' "$out/$key.words" | sed 's/^/    /' || true
	"$py" -I -c '
import re, sys
def c(p):
    ws = re.findall(r"[a-z0-9]+", open(p, encoding="utf-8").read().lower())
    return [ws.count(w) for w in ("not", "no", "only", "never")]
o, n = c(sys.argv[1]), c(sys.argv[2])
print("  not/no/only/never: %s -> %s%s" % (o, n, "" if o == n else "  DIFFERS"))
' "$out/$key.old" "$out/$key.new"
	if [ $mkdocs = yes ]; then
		lb=$("$py" -I "$tools/dash-in-p.py" "$out/$key.new" | wc -l | tr -d ' ')
		echo "  list breaks: $lb"
	fi
	echo "  audit left: $("$py" -I "$tools/style-audit.py" "$out/$key.new" | wc -l | tr -d ' ')"
done
