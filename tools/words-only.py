"""LB-Q24 (a)'s check: does a Markdown file keep the same words, in any order?

Usage: python -I words-only.py <old.md> <new.md>

Strips markup, punctuation and case, then compares the two files' words as
multisets, ignoring the joining words below. Prints each word added or
removed, with its count, and exits 1 if any; exits 0 when only layout changed.
Words inside code (`...` and fenced blocks) are compared too, as words.
"""
import collections
import re
import sys

JOINING = {"and", "or", "but", "so", "then", "also", "which", "that",
           "the", "a", "an"}


def words(path, body_only=False):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if body_only:       # drop headings and bold labels, keep the body
        text = re.sub(r"(?m)^#+ .*$", "", text)
        text = re.sub(r"\*\*[^*\n]+\*\*", "", text)
    text = re.sub(r"\]\(([^)]*)\)", r" \1 ", text)   # keep link targets as words
    text = text.lower()
    toks = re.findall(r"[a-z0-9À-ɏ]+(?:['’][a-z]+)?", text)
    return collections.Counter(t for t in toks if t not in JOINING)


old, new = words(sys.argv[1]), words(sys.argv[2])
removed = old - new
added = new - old
for w, n in sorted(removed.items()):
    print("removed %d× %s" % (n, w))
for w, n in sorted(added.items()):
    print("added   %d× %s" % (n, w))
# Words the new body adds beyond everything the old file held: what a
# heading or a bold label adds is left out, for a reader to read.
for w, n in sorted((words(sys.argv[2], True) - old).items()):
    print("body+   %d× %s" % (n, w))
sys.exit(1 if removed or added else 0)
