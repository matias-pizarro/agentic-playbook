"""Group style-audit.py's output by owner and page, as Markdown sections.

Usage: python -I style-audit-report.py <script.txt> <owners.tsv> <drop.txt>
owners.tsv: <path prefix>\t<owner>, the first matching prefix wins.
drop.txt: findings judged false, one "path:line: rule" per line.
A path starting src/, aw/ or pp/ is shown with its repo's name and without
that prefix; any other path is shown as it is.
"""
import collections
import re
import sys

NAMES = {
    "r2": "no `##` sections (rule 2)",
    "r3": "paragraph past four sentences (rule 3)",
    "r4": "items chained with semicolons (rule 4)",
    "r5": "label not bold, a candidate (rule 5)",
    "r6": "nested past two levels (rule 6)",
    "r9": "wall past about five lines (rule 9)",
    "rF": "list item indented by a count of spaces not a multiple of 4: MkDocs renders it flat",
    "rP": "a list under a paragraph indented 3 spaces: MkDocs renders it as text",
}

script, owners_tsv, drop_txt = sys.argv[1:4]
owners = [l.rstrip("\n").split("\t") for l in open(owners_tsv) if l.strip()]
drop = {l.strip() for l in open(drop_txt) if l.strip()}

by_owner = collections.defaultdict(lambda: collections.defaultdict(
    lambda: collections.defaultdict(list)))
for line in open(script):
    m = re.match(r"^(\S+?):(\d+): (r[0-9A-Z]): (.*)$", line.rstrip("\n"))
    if not m:
        continue
    path, ln, rule, _ = m.groups()
    if "%s:%s: %s" % (path, ln, rule) in drop:
        continue
    owner = next((o for p, o in owners if path.startswith(p)), "lead")
    by_owner[owner][path][rule].append(int(ln))


def ranges(nums):
    nums = sorted(set(nums))
    out, start, prev = [], nums[0], nums[0]
    for n in nums[1:] + [None]:
        if n is not None and n == prev + 1:
            prev = n
            continue
        out.append(str(start) if start == prev else "%d-%d" % (start, prev))
        if n is not None:
            start = prev = n
    return ", ".join(out)


REPO = {"src/": "src ", "aw/": "agentic_workflow ", "pp/": "playbook "}
for owner in sorted(by_owner):
    pages = by_owner[owner]
    total = sum(len(v) for p in pages.values() for v in p.values())
    print("## %s: %d page%s, %d findings\n" % (
        owner, len(pages), "" if len(pages) == 1 else "s", total))
    for path in sorted(pages):
        prefix = next((k for k in REPO if path.startswith(k)), None)
        if prefix:
            print("- **%s`%s`:**" % (REPO[prefix], path[len(prefix):]))
        else:
            print("- **`%s`:**" % path)
        for rule in sorted(pages[path]):
            lines = pages[path][rule]
            r = ranges(lines)
            word = "line" if re.fullmatch(r"\d+", r) else "lines"
            print("    - %s: %s %s" % (NAMES[rule], word, r))
    print()
