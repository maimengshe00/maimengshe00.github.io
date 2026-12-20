#!/usr/bin/env python3
# Regenerate README.md indexes for every Markdown subdirectory of src/.
# The root README.md (site homepage) is intentionally left untouched.
# Entries are ordered by the date in the filename, newest first.
# The daily directory is grouped by month with a heading per month.
# Works both locally and in GitHub Actions (path is relative to this script).
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / \x27src\x27
SKIP_DIRS = {\x27.vuepress\x27, \x27dist\x27, \x27dist-a\x27, \x27dist-b\x27, \x27dist-next\x27}
DATE_RE = re.compile(r\x27(20\\d{2}-\\d{2}-\\d{2})\x27)

def sort_key(name):
    m = DATE_RE.search(name)
    return (m.group(1) if m else \x27\x27, name)

def dedup_key(name):
    # Treat names differing only by separators/date hyphen as the same entry
    # (e.g. "二次元日报2026-12-07.md" and "二次元日报-2026-12-07.md").
    stem = name[:-3] if name.endswith(\x27.md\x27) else name
    return re.sub(r\x27[-_\\s]\x27, \x27\x27, stem).lower()

def dedup(files):
    # Keep one entry per normalized key; prefer the hyphenated (newer) name.
    best = {}
    for f in files:
        k = dedup_key(f)
        if k not in best or (\x27-\x27 in f and \x27-\x27 not in best[k]):
            best[k] = f
    return list(best.values())

def month_label(f):
    m = DATE_RE.search(f)
    if not m:
        return \x27未标注日期\x27
    y, mo = m.group(1).split(\x27-\x27)[:2]
    return \x27{}年{}月\x27.format(y, int(mo))

for dirpath, dirnames, filenames in os.walk(SRC):
    dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
    folder = Path(dirpath)
    if folder == SRC:
        continue
    mds = sorted((f for f in filenames if f.endswith(\x27.md\x27) and f != \x27README.md\x27),
                 key=sort_key, reverse=True)
    mds = dedup(mds)
    if not mds:
        continue
    rel = folder.relative_to(SRC).as_posix()
    lines = [\x27# \x27 + folder.name, \x27\x27]
    if folder.name == \x27二次元日报\x27:
        # Group by month, newest first; keep date-descending order within each month.
        groups = {}
        for f in mds:
            groups.setdefault(month_label(f), []).append(f)
        for label, items in sorted(groups.items(), key=lambda kv: sort_key(kv[1][0])[0], reverse=True):
            lines.append(\x27## \x27 + label)
            lines.append(\x27\x27)
            for f in items:
                title = f[:-3]
                lines.append(\x27- [\x27 + title + \x27](\x27 + \x27/\x27 + rel + \x27/\x27 + title + \x27.html)\x27)
            lines.append(\x27\x27)
    else:
        for f in mds:
            title = f[:-3]
            lines.append(\x27- [\x27 + title + \x27](\x27 + \x27/\x27 + rel + \x27/\x27 + title + \x27.html)\x27)
    (folder / \x27README.md\x27).write_text(\x27\\n\x27.join(lines).rstrip() + \x27\\n\x27, encoding=\x27utf-8\x27)
    print(\x27INDEX\x27, rel, len(mds))
