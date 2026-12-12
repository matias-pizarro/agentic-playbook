#!/bin/sh
# A sweep branch's doc check, the measurable part (librarian, 2 Dec 2026).
# Usage: sweep-check.sh <repo> <base ref> <head commit> <out dir>
# For each .md file the branch changes: the words removed and added
# (words-only.py, LB-Q24 (a)), the counts of not/no/only/never before and
# after, the list-break check where MkDocs renders it (src and the playbook),
# and the style audit of the new page. The files land in <out dir>, under
# each page's own path. A page the branch deletes is named and skipped. A
# checker that fails is named, and the script exits 1 after the last page.
set -eu
repo=$1 base=$2 head=$3 out=$4
tools=$(dirname "$0")
# The playbook's venv, beside this folder; PY names another.
python=${PY:-$tools/../.venv/bin/python}
mkdir -p "$out"
merge_base=$(git -C "$repo" merge-base "$base" "$head")
echo "base $base = $(git -C "$repo" rev-parse "$base"); merge-base $merge_base"
git -C "$repo" diff --stat "$merge_base" "$head"
case $repo in *agentic_workflow*) mkdocs=no ;; *) mkdocs=yes ;; esac
failures=$out/.failures
: > "$failures"

# run_checker <label> <output file> <command>...: the command's output to the
# file; a failure (exit 2 or more, or a Python traceback) is noted.
run_checker() {
	label=$1 output=$2
	shift 2
	status=0
	"$@" > "$output" 2> "$output.err" || status=$?
	if [ "$status" -ge 2 ] || [ -s "$output.err" ]; then
		echo "  $label: FAILED (exit $status), see $output.err"
		echo "$label $output" >> "$failures"
		return 1
	fi
	return 0
}

git -C "$repo" diff --name-status --no-renames "$merge_base" "$head" -- '*.md' |
while read -r change path; do
	echo "== $path"
	if [ "$change" = D ]; then
		echo "  deleted by the branch: not checked"
		continue
	fi
	page=$out/$path
	mkdir -p "$(dirname "$page")"
	git -C "$repo" show "$merge_base:$path" > "$page.old" 2> /dev/null || : > "$page.old"
	git -C "$repo" show "$head:$path" > "$page.new"
	# words-only.py exits 1 when the words differ, so only 2 or more fails.
	if run_checker words "$page.words" "$python" -I "$tools/words-only.py" "$page.old" "$page.new"; then
		removed=$(grep -c '^removed' "$page.words" || true)
		added=$(grep -c '^added' "$page.words" || true)
		if [ "$removed" = 0 ] && [ "$added" = 0 ]; then
			echo "  words: same"
		else
			echo "  words: $removed removed, $added added kinds"
			grep '^removed' "$page.words" | sed 's/^/    /' || true
		fi
	fi
	run_checker counts "$page.counts" "$python" -I -c '
import re, sys
def counts(path):
    words = re.findall(r"[a-z0-9]+", open(path, encoding="utf-8").read().lower())
    return [words.count(word) for word in ("not", "no", "only", "never")]
old, new = counts(sys.argv[1]), counts(sys.argv[2])
print("  not/no/only/never: %s -> %s%s" % (old, new, "" if old == new else "  DIFFERS"))
' "$page.old" "$page.new" && cat "$page.counts"
	if [ "$mkdocs" = yes ] &&
		run_checker "list breaks" "$page.breaks" "$python" -I "$tools/dash-in-p.py" "$page.new"; then
		echo "  list breaks: $(wc -l < "$page.breaks" | tr -d ' ')"
	fi
	if run_checker audit "$page.audit" "$python" -I "$tools/style-audit.py" "$page.new"; then
		echo "  audit left: $(wc -l < "$page.audit" | tr -d ' ')"
	fi
done

if [ -s "$failures" ]; then
	echo "checkers failed: $(wc -l < "$failures" | tr -d ' '), listed in $failures"
	exit 1
fi
