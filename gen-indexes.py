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


def month_label(f):
    m = DATE_RE.search(f)
    if not m:
        return '未标注日期'
    y, mo = m.group(1).split('-')[:2]
    return '{}年{}月'.format(y, int(mo))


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
    if folder.name == '二次元日报':
        # Group by month, newest first; keep date-descending order within each month.
        groups = {}
        for f in mds:
            groups.setdefault(month_label(f), []).append(f)
        for label, items in sorted(groups.items(),
                                   key=lambda kv: sort_key(kv[1][0])[0], reverse=True):
            lines.append('## ' + label)
            lines.append('')
            for f in items:
                title = f[:-3]
                lines.append('- [' + title + '](/' + rel + '/' + title + '.html)')
            lines.append('')
    else:
        for f in mds:
            title = f[:-3]
            lines.append('- [' + title + '](/' + rel + '/' + title + '.html)')
    (folder / 'README.md').write_text('\n'.join(lines).rstrip() + '\n', encoding='utf-8')
    print('INDEX', rel, len(mds))
