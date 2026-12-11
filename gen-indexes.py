#!/usr/bin/env python3
# Regenerate README.md indexes for every Markdown subdirectory of src/.
# The root README.md (site homepage) is intentionally left untouched.
# Entries are ordered by the date in the filename, newest first.
# Works both locally and in GitHub Actions (path is relative to this script).
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'src'
SKIP_DIRS = {'.vuepress', 'dist', 'dist-a', 'dist-b', 'dist-next'}
DATE_RE = re.compile(r'(20\d{2}-\d{2}-\d{2})')

def sort_key(name):
    m = DATE_RE.search(name)
    return (m.group(1) if m else '', name)

def dedup_key(name):
    # Treat names differing only by separators/date hyphen as the same entry
    # (e.g. "二次元日报2026-12-07.md" and "二次元日报-2026-12-07.md").
    stem = name[:-3] if name.endswith('.md') else name
    return re.sub(r'[-_\s]', '', stem).lower()

def dedup(files):
    # Keep one entry per normalized key; prefer the hyphenated (newer) name.
    best = {}
    for f in files:
        k = dedup_key(f)
        if k not in best or ('-' in f and '-' not in best[k]):
            best[k] = f
    return list(best.values())

for dirpath, dirnames, filenames in os.walk(SRC):
    dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
    folder = Path(dirpath)
    if folder == SRC:
        continue
    mds = sorted((f for f in filenames if f.endswith('.md') and f != 'README.md'),
                 key=sort_key, reverse=True)
    mds = dedup(mds)
    if not mds:
        continue
    rel = folder.relative_to(SRC).as_posix()
    lines = ['# ' + folder.name, '']
    for f in mds:
        title = f[:-3]
        lines.append('- [' + title + '](/' + rel + '/' + title + '.html)')
    (folder / 'README.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('INDEX', rel, len(mds))
