#!/usr/bin/env python3
"""outliers.py - rank the reels you collected by how far each one beat its own account, and say what the winners share.

  python3 outliers.py reels.tsv
  python3 outliers.py reels.tsv --top 10 --md ~/.claude/instagram/viral.md

reels.tsv is tab-separated, one reel per line, with a header line:

  account   views   url   first_line   [posted]

'views' takes 48200, 48,200, 48.2K or 1.3M. 'first_line' is what the reel says (or shows) in its first seconds.
Collect at least five reels per account: the baseline is the median of that account's reels, so one lucky post
can't set it. Plain Python 3, no installs, nothing leaves the machine.
"""

import csv
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOOKS = os.path.join(HERE, '..', 'gram-hook', 'hooks.json')


def views(v):
    v = (v or '').strip().replace(',', '').upper()
    m = re.match(r"^([\d.]+)\s*([KMB]?)$", v)
    if not m:
        return None
    return int(float(m.group(1)) * {'': 1, 'K': 1e3, 'M': 1e6, 'B': 1e9}[m.group(2)])


def load_hooks():
    for path in (HOOKS, os.path.expanduser('~/.claude/skills/gram-hook/hooks.json')):
        if os.path.exists(path):
            with open(path, encoding='utf-8') as f:
                hooks = json.load(f)['hooks']
            for h in hooks:
                h['re'] = re.compile(h['match'], re.I)
            return hooks
    return []


def formula(line, hooks):
    for h in hooks:
        if h['re'].search(line.strip()):
            return '#%d %s' % (h['n'], h['name'])
    return ''


def main(argv):
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__.strip())
        return 0
    path, top, md = argv[0], 10, None
    it = iter(argv[1:])
    for a in it:
        if a == '--top':
            top = int(next(it))
        elif a == '--md':
            md = os.path.expanduser(next(it))
    with open(path, encoding='utf-8') as f:
        rows = [r for r in csv.DictReader(f, delimiter='\t')]
    reels = []
    for r in rows:
        v = views(r.get('views'))
        if v is None or not (r.get('account') or '').strip():
            continue
        reels.append({'account': r['account'].strip(), 'views': v, 'url': (r.get('url') or '').strip(),
                      'line': (r.get('first_line') or '').strip(), 'posted': (r.get('posted') or '').strip()})
    if not reels:
        print('no usable rows: check the header (account, views, url, first_line) and that it is tab-separated',
              file=sys.stderr)
        return 1
    by = {}
    for r in reels:
        by.setdefault(r['account'], []).append(r['views'])
    thin = sorted(a for a, v in by.items() if len(v) < 5)
    hooks = load_hooks()
    for r in reels:
        base = statistics.median(by[r['account']])
        r['x'] = r['views'] / base if base else 0
        r['formula'] = formula(r['line'], hooks)
    reels.sort(key=lambda r: -r['x'])

    out = []
    out.append('OUTLIERS  -  %d reels from %d accounts  -  each against its own account\'s median' % (len(reels), len(by)))
    out.append('=' * 86)
    for r in reels[:top]:
        out.append('%6.1fx  %10s views  %-18s %s' % (r['x'], '{:,}'.format(r['views']), r['account'][:18], r['formula'] or '-'))
        if r['line']:
            out.append('          "%s"' % (r['line'][:72] + ('...' if len(r['line']) > 72 else '')))
        if r['url']:
            out.append('          %s' % r['url'])
    out.append('-' * 86)
    n = max(1, len(reels) // 3)
    hi, lo = reels[:n], reels[-n:]

    def share(group, key):
        return 100.0 * sum(1 for r in group if r[key]) / len(group)

    def avg_words(group):
        ls = [len(r['line'].split()) for r in group if r['line']]
        return sum(ls) / len(ls) if ls else 0
    out.append('TOP THIRD vs BOTTOM THIRD')
    out.append('  matches a known hook formula    %3.0f%%  vs %3.0f%%' % (share(hi, 'formula'), share(lo, 'formula')))
    out.append('  words in the first line         %4.1f  vs %4.1f' % (avg_words(hi), avg_words(lo)))
    forms = {}
    for r in hi:
        if r['formula']:
            forms[r['formula']] = forms.get(r['formula'], 0) + 1
    if forms:
        out.append('  formulas in the top third: ' + ', '.join('%s (%d)' % kv for kv in sorted(forms.items(), key=lambda kv: -kv[1])))
    if thin:
        out.append('  thin baseline (fewer than 5 reels, multiples are rough): ' + ', '.join(thin))
    out.append('Views alone say nothing: a big account doing its usual numbers is not a signal. A multiple of 3x or more')
    out.append('over the account\'s own median is. With fewer than about 30 reels, treat any pattern above as a hunch.')
    text = '\n'.join(out)
    print(text)
    if md:
        os.makedirs(os.path.dirname(md) or '.', exist_ok=True)
        with open(md, 'w', encoding='utf-8') as f:
            f.write('```\n' + text + '\n```\n')
        print('\nsaved to %s' % md)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
