#!/usr/bin/env python3
"""captioncheck.py - see an Instagram caption the way the feed shows it, and check it before it goes out.

  python3 captioncheck.py caption.txt
  python3 captioncheck.py caption.txt --search "reel scripts,instagram growth"

Use - to read from stdin. Plain Python 3, no installs, nothing leaves the machine.
"""

import re
import sys

FEED_CHARS = 125     # about what the feed shows before "... more"; it varies a little by phone
MAX_CHARS = 2200     # Instagram's caption limit
MAX_TAGS = 5         # Instagram's limit per post and reel since December 2025
ASKS = re.compile(r"\b(comment|follow|dm me|send me|save this|share this|tag (a|someone)|link in (my )?bio|subscribe)\b", re.I)


def read(arg):
    if arg == '-':
        return sys.stdin.read()
    with open(arg, encoding='utf-8') as f:
        return f.read()


def box(text, width=56):
    shown = text[:FEED_CHARS].replace('\n', ' ')
    lines, line = [], ''
    for w in shown.split(' '):
        if len(line) + len(w) + 1 > width:
            lines.append(line)
            line = w
        else:
            line = (line + ' ' + w).strip()
    lines.append(line)
    top = '  .' + '-' * (width + 2) + '.'
    body = ['  | ' + l.ljust(width) + ' |' for l in lines]
    end = "  '" + '-' * (width - 6) + " more '"
    return '\n'.join([top] + body + [end])


def main(argv):
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__.strip())
        return 0
    text = read(argv[0]).strip()
    search = []
    if '--search' in argv:
        search = [s.strip() for s in argv[argv.index('--search') + 1].split(',') if s.strip()]
    first = text.split('\n', 1)[0]
    tags = re.findall(r'(?<![\w#])#\w+', text)
    asks = ASKS.findall(text)
    out = ['WHAT A STRANGER SEES IN THE FEED', box(text), '']
    checks = []

    def check(ok, name, msg):
        checks.append(('ok  ' if ok is True else 'FIX ' if ok is False else 'look', name, msg))

    check(len(text) <= MAX_CHARS, 'LENGTH', '%d of %d characters' % (len(text), MAX_CHARS))
    check(len(first) <= FEED_CHARS or None, 'FIRST LINE',
          '%d characters%s' % (len(first), '' if len(first) <= FEED_CHARS else ': the feed cuts it before it ends'))
    check(len(tags) <= MAX_TAGS, 'HASHTAGS', '%d: %s' % (len(tags), ' '.join(tags) or 'none') if len(tags) <= MAX_TAGS
          else '%d, Instagram takes %d at most' % (len(tags), MAX_TAGS))
    n_ask = len(set(a[0].lower() if isinstance(a, tuple) else a.lower() for a in asks))
    check(n_ask <= 2 or None, 'ONE ASK', 'no ask' if not n_ask else '%d kinds of ask: %s' % (
        n_ask, ', '.join(sorted(set((a[0] if isinstance(a, tuple) else a).lower() for a in asks)))))
    if search:
        missing = [s for s in search if s.lower() not in text.lower()]
        check(not missing, 'SEARCH WORDS', '%d of %d in the caption%s' % (
            len(search) - len(missing), len(search), (', missing: ' + ', '.join(missing)) if missing else ''))
    for mark, name, msg in checks:
        out.append('  %s  %-13s %s' % (mark, name, msg))
    out.append('')
    out.append('Instagram search reads the caption, so the words people would type to find this belong in it, said plainly.')
    print('\n'.join(out))
    return 1 if any(c[0] == 'FIX ' for c in checks) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
