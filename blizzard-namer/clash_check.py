#!/usr/bin/env python3
'''clash_check.py - name-clash check for Blizzard Namer. Author: AVemmos.
Standard library only, no network.

  python clash_check.py --against names.txt "Name One" "Name Two"
  python clash_check.py --selftest

names.txt: one existing name per line (full listing titles are fine; - reads stdin).
CLASH  same or nearly the same as a name or its brand part
SHARED shares a distinctive word with a short brand part (heads-up only)
CLEAR  neither
'''
import difflib
import re
import sys

STOP = set('''a an and are any ask best bot build buy can check data demo find for free
from get give has have how into its just live make more new not now one our out real see
skill agent agents tool the this that them then they what when with you your who why will
all app test'''.split())
SEP = re.compile(r'\s*(?::|\||—|–|\s-\s)\s*')
NEAR = 0.85


def words(s):
    return re.findall(r'[a-z0-9]+', s.lower())


def brand(name):
    '''Text before the first colon, pipe or dash: the part people say aloud.'''
    parts = [p for p in SEP.split(name.strip(), maxsplit=1) if words(p)]
    return parts[0] if parts else name


def distinctive(s):
    out = set()
    for w in words(s):
        if w in STOP:
            continue
        if len(w) > 3 and w.endswith('s'):
            w = w[:-1]
        if len(w) >= 3 and w not in STOP:
            out.add(w)
    return out


def check(cand, existing):
    '''Return (level, reason) for one candidate name.'''
    c = ''.join(words(cand))
    shared = []
    for name in existing:
        b = brand(name)
        for target in (b, name):
            t = ''.join(words(target))
            if not t:
                continue
            if c == t:
                return 'CLASH', 'same as [%s]' % name
            if difflib.SequenceMatcher(None, c, t).ratio() >= NEAR:
                return 'CLASH', 'nearly the same as [%s]' % b
        if len(words(b)) <= 4:
            hit = distinctive(cand) & distinctive(b)
            if hit:
                shared.append('%s with [%s]' % (sorted(hit)[0], b))
    if shared:
        return 'SHARED', '; '.join(shared[:3])
    return 'CLEAR', 'no match in %d names' % len(existing)


def load(path):
    if path == '-':
        return [l.strip() for l in sys.stdin if l.strip()]
    with open(path, encoding='utf-8-sig') as f:
        return [l.strip() for l in f if l.strip()]


def selftest():
    shelf = ['Shelf Elf: find an agent and test it live, no install',
             'Scout: 50 open jobs for your resume', 'buy this if you are cool',
             'POFI Trend Scout', 'Santa-fy: make anything merry']
    cases = [('Shelf Elf', 'CLASH'), ('Shelf Elk', 'CLASH'), ('Santa Fy', 'CLASH'),
             ('Snow Scout', 'SHARED'), ('Cool Your Jets', 'CLEAR'), ('Flurry Desk', 'CLEAR')]
    bad = []
    for cand, want in cases:
        got = check(cand, shelf)[0]
        if got != want:
            bad.append((cand, want, got))
    print('selftest: %d/%d ok' % (len(cases) - len(bad), len(cases)))
    for cand, want, got in bad:
        print('  FAIL %s: wanted %s, got %s' % (cand, want, got))
    return 1 if bad else 0


def main(argv):
    try:
        sys.stdout.reconfigure(errors='replace')
    except Exception:
        pass
    if '--selftest' in argv:
        return selftest()
    if '--against' not in argv or argv.index('--against') + 1 >= len(argv):
        print(__doc__)
        return 2
    i = argv.index('--against')
    existing = load(argv[i + 1])
    cands = [a for a in argv[:i] + argv[i + 2:] if words(a)]
    if not existing:
        print('NOT CHECKED: the names file is empty.')
        return 1
    print('Checked %d candidate(s) against %d name(s).' % (len(cands), len(existing)))
    for c in cands:
        level, why = check(c, existing)
        print('%-6s %s - %s' % (level, c, why))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
