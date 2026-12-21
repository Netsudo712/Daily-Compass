#!/usr/bin/env python3
"""hookcheck.py - score reel hooks before you film them.

  python3 hookcheck.py score hooks.txt                one hook per line, ranked best first
  python3 hookcheck.py score "Claude just killed interior design."

Use - to read from stdin. Plain Python 3, no installs, nothing leaves the machine.
The formulas live in hooks.json next to this file.

A score finds weak hooks. It can't promise a strong one will travel.
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WPM = 180

NUMBER_WORDS = set("""zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen
sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million
billion half double triple""".split())
OPENERS = set("""the this that these a an i you my your so it there here we they he she if when what how why stop
someone everyone nobody now just today and but""".split())
QUESTION_OPEN = re.compile(r"^(can|could|do|does|did|is|are|was|were|have|has|will|would|should|what|why|how|who|"
                           r"which|when|where|ever)\b", re.I)
WARMUP = re.compile(r"^(hey|hi|hello|yo|what'?s up)\b(?!,? \w+ just)|\bstop scrolling\b|\b(in (this|today'?s) "
                    r"(video|reel)|today i'?m going to|let me show you|so today|watch (till|until|to) the end|"
                    r"wait for it|you won'?t believe)\b|^pov\b", re.I)
HEDGES = re.compile(r"\b(kind of|sort of|maybe|might|probably|i think|basically|pretty much|somewhat|almost)\b", re.I)
VAGUE = re.compile(r"\b(a lot|lots|many|some|tons? of|so much|crazy|insane|game.?changer|mind.?blowing|super)\b", re.I)


def read(arg):
    if arg == '-':
        return sys.stdin.read()
    if os.path.isfile(arg):
        with open(arg, encoding='utf-8') as f:
            return f.read()
    return arg


def load_hooks():
    for path in (os.path.join(HERE, 'hooks.json'), os.path.expanduser('~/.claude/skills/gram-hook/hooks.json')):
        if os.path.isfile(path):
            with open(path, encoding='utf-8') as f:
                return json.load(f)['hooks']
    return []


def concrete(text):
    words = re.findall(r"[A-Za-z0-9$][\w'$%.-]*", text)
    n = 0
    for i, w in enumerate(words):
        bare = w.strip('.,').lower()
        if re.search(r'\d|\$|%', w) or bare in NUMBER_WORDS or (w[0].isupper() and (i or bare not in OPENERS)):
            n += 1
    return n


def score_hook(text, hooks):
    text = text.strip()
    first = re.split(r'(?<=[.!?])\s+', text)[0]
    c, flags = {}, []

    conc, vague = concrete(first), VAGUE.findall(first)
    c['CONCRETE'] = max(0, min(100, 35 * conc - 25 * len(vague)))
    if vague:
        flags.append('vague: %s' % ', '.join(sorted(set(v.lower() for v in vague))))

    question = first.endswith('?') or bool(QUESTION_OPEN.search(first))
    c['STATEMENT'] = 0 if question else 100
    if question:
        flags.append('a question')

    secs = len(first.split()) / WPM * 60
    c['LENGTH'] = 100 if secs <= 3.0 else max(0, int(100 - (secs - 3.0) * 45))
    if secs > 3.0:
        flags.append('long: %.1f s to say' % secs)

    hedges, warm = HEDGES.findall(text), WARMUP.search(first)
    c['STRAIGHT'] = 0 if warm else max(0, 100 - 40 * len(hedges))
    if warm:
        flags.append('a warm-up')
    if hedges:
        flags.append('hedging: %s' % ', '.join(sorted(set(h.lower() for h in hedges))))

    formula = next((h for h in hooks if re.search(h['match'], text, re.I)), None)
    c['SHAPE'] = 100 if formula else 40

    weights = {'CONCRETE': 0.24, 'STATEMENT': 0.2, 'LENGTH': 0.2, 'STRAIGHT': 0.2, 'SHAPE': 0.16}
    total = sum(c[k] * w for k, w in weights.items())
    if question or warm:
        total = min(total, 35)
    verdict = 'FILM IT' if total >= 75 else 'REWORK' if total >= 50 else 'DROP IT'
    return {'text': text, 'checks': c, 'flags': flags, 'formula': formula, 'total': round(total), 'verdict': verdict}


def cmd_score(args):
    hooks = load_hooks()
    text = read(args[0]) if args else read('-')
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith('#')]
    if not lines:
        print('no hooks to score', file=sys.stderr)
        return 1
    results = sorted((score_hook(l, hooks) for l in lines), key=lambda r: -r['total'])
    print('HOOKS, BEST FIRST')
    print('=' * 72)
    for i, r in enumerate(results):
        f = r['formula']
        print('%s %3d  %-8s %s' % ('>>' if i == 0 else '  ', r['total'], r['verdict'], r['text'][:56] + ('...' if len(r['text']) > 56 else '')))
        print('          %s%s' % ('#%d %s' % (f['n'], f['name']) if f else 'no formula', ('  |  ' + '; '.join(r['flags'])) if r['flags'] else ''))
    print('-' * 72)
    top = results[0]['checks']
    print('  ' + '  '.join(top))
    print('  ' + '  '.join(('%d' % v).rjust(len(k)) for k, v in top.items()) + '   (the top hook)')
    return 0


def main(argv):
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__.strip())
        return 0
    if argv[0] == 'score':
        return cmd_score(argv[1:])
    print('unknown command %r: use score' % argv[0], file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
