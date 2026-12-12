"""Print, for each Markdown file given, the lists MkDocs breaks:

- a paragraph rendered with a literal list marker inside it (`- `, `* `,
  `+ ` or `1. `): a list written without a blank line above it;
- a list item indented by a count of spaces not a multiple of 4, which
  Python-Markdown renders flat, as a sibling, not nested (forgemaster,
  2 Dec 2026 23:26)."""
import re
import sys

import markdown

EXT = ["admonition", "attr_list", "footnotes", "md_in_html", "tables",
       "pymdownx.superfences", "pymdownx.details"]

for path in sys.argv[1:]:
    with open(path, encoding="utf-8") as source:
        text = source.read()
    html = markdown.markdown(text, extensions=EXT)
    for para in re.findall(r"<p>(.*?)</p>", html, flags=re.S):
        if re.search(r"\n(?:[-*+]|\d+[.)]) ", para):
            first = re.sub(r"<[^>]+>", "", para.split("\n", 1)[0])[:70]
            print(f"{path}: {first}")
    fence = False
    lines = text.split("\n")
    front = 0
    if lines and lines[0].strip() == "---":     # front matter, not Markdown
        front = next((i for i in range(1, len(lines))
                      if lines[i].strip() == "---"), 0) + 1
    for line_number, line in enumerate(lines, 1):
        if line_number <= front:
            continue
        if re.match(r"^\s*(```|~~~)", line):
            fence = not fence
        indent_match = None if fence else re.match(r"^( +)(?:[-*+]|\d+[.)]) ", line)
        if indent_match and len(indent_match.group(1)) % 4:
            print(f"{path}:{line_number}: list item indented {len(indent_match.group(1))} spaces")
