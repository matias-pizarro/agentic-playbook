"""Check a static site opened over file://: every relative href and src in
every .html file names a file that exists. Prints FAIL lines and a summary.

Usage: python -I file-links.py <site dir>
"""
import os
import re
import sys
from urllib.parse import unquote, urlsplit

root = sys.argv[1]
pat = re.compile(r'(?:href|src)="([^"]+)"')
pages = targets = fails = 0
for d, _, files in os.walk(root):
    for f in files:
        if not f.endswith(".html"):
            continue
        pages += 1
        path = os.path.join(d, f)
        for t in pat.findall(open(path, encoding="utf-8").read()):
            u = urlsplit(t)
            if u.scheme or t.startswith(("#", "//", "mailto:", "data:", "javascript:")):
                continue
            p = unquote(u.path)
            if not p:
                continue
            targets += 1
            full = os.path.normpath(os.path.join(root if p.startswith("/") else d, p.lstrip("/")))
            if os.path.isdir(full) or not os.path.exists(full):
                fails += 1
                print("FAIL %s -> %s" % (os.path.relpath(path, root), t))
print("pages %d, relative targets %d, failures %d" % (pages, targets, fails))
