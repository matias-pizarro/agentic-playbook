"""Flag the measurable failures of writing.md's layout rules in Markdown files.

Usage: python -I style-audit.py [--outline] <file.md>...

Prints one line per finding: path:line: rule: detail. The rules checked:
  r2  a page with more than three paragraphs and no `##` heading
  r3  a paragraph of more than four sentences
  r4  a sentence chaining three or more items with semicolons
  r5  a bullet opening with a short label and a colon, the label not bold
  r6  a list nested deeper than two levels
  r9  a paragraph or bullet past about five screen lines (WIDTH chars a line),
      or a table cell past about five lines of a narrow column
Rules 1, 5 and 7 need a reader; `--outline` prints each page's headings and
the first line under its title for that read.
"""
import re
import sys

WIDTH = 100          # rendered characters per screen line, md-html's body
CELL = 300           # a table cell past this many characters is a wall

ABBR = re.compile(r"\b(e\.g|i\.e|etc|vs|cf|approx|no|incl)\.", re.I)


def plain(text):
    """Rendered text, roughly: markup, links and code ticks stripped."""
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]*)\]\[[^\]]*\]", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"[*_`]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def sentences(text):
    protected = ABBR.sub(lambda abbreviation: abbreviation.group(0).replace(".", "․"), text)
    # A path or version like v2.28.0 or `a.md` holds no sentence end.
    parts = re.split(r"(?<=[.!?])[\"')\]]*\s+(?=[A-Z0-9`*\"(\[])", protected)
    return [p for p in parts if p.strip()]


def blocks(lines):
    """Yield (kind, start_line, text, indent) for each block outside code."""
    i, n = 0, len(lines)
    fence = None
    in_comment = False
    if lines and lines[0].strip() == "---":           # front matter
        j = 1
        while j < n and lines[j].strip() != "---":
            j += 1
        i = j + 1
    para, pstart = [], 0
    item, istart, iindent = [], 0, 0

    def flush_para():
        nonlocal para
        if para:
            yield_list.append(("para", pstart, " ".join(para), 0))
            para = []

    def flush_item():
        nonlocal item
        if item:
            yield_list.append(("item", istart, " ".join(item), iindent))
            item = []

    yield_list = []
    in_list = False
    while i < n:
        raw = lines[i]
        s = raw.strip()
        fence_match = re.match(r"^(\s*)(```+|~~~+)", raw)
        if fence:
            if fence_match and fence_match.group(2)[0] == fence[0] and len(fence_match.group(2)) >= len(fence):
                fence = None
            i += 1
            continue
        if fence_match:
            flush_para(); flush_item()
            fence = fence_match.group(2)
            i += 1
            continue
        if in_comment:
            if "-->" in s:
                in_comment = False
            i += 1
            continue
        if s.startswith("<!--") and "-->" not in s:
            in_comment = True
            i += 1
            continue
        if not s:
            flush_para(); flush_item()
            i += 1
            continue
        list_match = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", raw)
        if s.startswith("#"):
            flush_para(); flush_item(); in_list = False
            level = len(s) - len(s.lstrip("#"))
            yield_list.append(("h%d" % level, i + 1, s.lstrip("#").strip(), 0))
        elif s.startswith("|"):
            flush_para(); flush_item()
            if not re.match(r"^\|?[\s:|-]+\|?$", s):
                for cell in s.strip("|").split("|"):
                    yield_list.append(("cell", i + 1, cell.strip(), 0))
        elif list_match:
            flush_para(); flush_item()
            in_list = True
            item = [list_match.group(3)]
            istart, iindent = i + 1, len(list_match.group(1).expandtabs(4))
        elif s.startswith(">"):
            flush_item()
            if not para:
                pstart = i + 1
            para.append(s.lstrip("> "))
        elif item and (raw.startswith(" ") or raw.startswith("\t") or in_list):
            if raw.startswith(" ") or raw.startswith("\t"):
                indent = len(raw) - len(raw.lstrip())
                if indent > iindent and not item[-1] == "":
                    item.append(s)
                else:
                    # an indented paragraph under the item, after a blank line
                    flush_item()
                    para, pstart = [s], i + 1
            else:
                item.append(s)          # lazy continuation
        else:
            if not para:
                pstart = i + 1
                if not (raw.startswith(" ") or raw.startswith("\t")):
                    in_list = False
            para.append(s)
        i += 1
    flush_para(); flush_item()
    return yield_list


def audit(path, outline=False):
    with open(path, encoding="utf-8") as source:
        lines = source.read().split("\n")
    out = []
    bl = blocks(lines)
    # r6: nesting, from item indents within each run of items
    stack = []
    for kind, ln, text, ind in bl:
        if kind != "item":
            if kind.startswith("h") or kind == "cell":
                stack = []
            continue
        while stack and stack[-1] > ind:
            stack.pop()
        if not stack or stack[-1] < ind:
            stack.append(ind)
        if len(stack) > 2:
            out.append((ln, "r6", "list nested %d levels" % len(stack)))
    headings2 = sum(1 for k, *_ in bl if k in ("h2",))
    paras = 0
    for kind, ln, text, ind in bl:
        if kind.startswith("h"):
            continue
        t = plain(text)
        if not t:
            continue
        if kind == "para":
            paras += 1
        if kind == "item" and re.match(r"^[A-Za-z][\w' /()-]{0,40}:\s", text) \
                and not text.startswith("**"):
            out.append((ln, "r5", "label not bold: %s" % text.split(":")[0]))
        if kind == "cell":
            if len(t) > CELL:
                out.append((ln, "r9", "table cell of %d chars" % len(t)))
            continue
        if len(t) > 5 * WIDTH:
            out.append((ln, "r9", "%s of %d chars, about %d lines" %
                        ("bullet" if kind == "item" else "paragraph",
                         len(t), -(-len(t) // WIDTH))))
        ss = sentences(t)
        if kind == "para" and len(ss) > 4:
            out.append((ln, "r3", "paragraph of %d sentences" % len(ss)))
        for s in ss:
            # semicolons inside brackets separate citations, not items
            bare = s
            while True:
                nxt = re.sub(r"\([^()]*\)", "", bare)
                if nxt == bare:
                    break
                bare = nxt
            if bare.count(";") >= 2:
                out.append((ln, "r4", "%d semicolons in one sentence: %s" %
                            (bare.count(";"), s[:60])))
    if paras > 3 and headings2 == 0:
        out.append((1, "r2", "%d paragraphs, no ## heading" % paras))
    for ln, rule, detail in sorted(out):
        print("%s:%d: %s: %s" % (path, ln, rule, detail))
    if outline:
        title_seen = False
        for kind, ln, text, ind in bl:
            if kind.startswith("h"):
                print("  %s%s %s" % ("  " * (int(kind[1]) - 1), "#" * int(kind[1]), text))
                if kind == "h1":
                    title_seen = True
            elif title_seen:
                print("    FIRST: %s" % plain(text)[:200])
                title_seen = False


args = sys.argv[1:]
outline = False
if args and args[0] == "--outline":
    outline, args = True, args[1:]
for p in args:
    audit(p, outline)
