#!/usr/bin/env python3
'''check_writeup.py: offline checks for SUBMISSION.md (standard library, no network). Author: AVemmos'''
import argparse
import re
import sys

LIMITS = {'tagline': 12, 'short': 50, 'medium': 150, 'long': 400}


def sections(text):
    out, name, level, buf = [], None, 0, []
    for line in text.splitlines():
        m = re.match(r'^(#{2,3})\s+(.*\S)\s*$', line)
        if m:
            if name is not None:
                out.append((level, name, '\n'.join(buf).strip()))
            level, name, buf = len(m.group(1)), m.group(2), []
        elif name is not None:
            buf.append(line)
    if name is not None:
        out.append((level, name, '\n'.join(buf).strip()))
    return out


def table_rows(body):
    rows = []
    for line in body.splitlines():
        line = line.strip()
        if not line.startswith('|'):
            continue
        cells = [c.strip() for c in line.strip('|').split('|')]
        if set(''.join(cells)) <= set('-: '):
            continue
        rows.append(cells)
    return rows[1:]


def words(s):
    return len(s.split())


def check(text, me=None, need=None):
    fails, warns, notes, body_of = [], [], [], {}
    for level, name, body in sections(text):
        if level == 2:
            body_of[name.lower().split()[0]] = body
            continue
        m = re.search(r'\(limit:\s*(\d+)\s*(word|char)', name, re.I)
        if not m:
            notes.append('field %s: %d words, no limit given' % (name, words(body)))
            continue
        lim, unit = int(m.group(1)), m.group(2).lower()
        n = words(body) if unit == 'word' else len(body)
        (fails if n > lim else notes).append('field %s: %d %ss%s' % (name, n, unit, ' OVER' if n > lim else ''))
    for key, lim in LIMITS.items():
        n = words(body_of.get(key, ''))
        if n == 0:
            fails.append('%s: missing' % key)
        elif n > lim:
            fails.append('%s: %d words, limit %d OVER' % (key, n, lim))
        elif key != 'tagline' and n < 0.6 * lim:
            warns.append('%s: only %d of %d words' % (key, n, lim))
        else:
            notes.append('%s: %d/%d words' % (key, n, lim))
    if '\n' in body_of.get('tagline', ''):
        warns.append('tagline: more than one line')
    rows = [r for r in table_rows(body_of.get('built', '')) if len(r) >= 3]
    if not rows:
        fails.append('built versus bought: table missing')
    elif not any(r[1].lower().startswith('built') for r in rows):
        warns.append('no row marked built: say what you made yourself')
    long_l, sellers = body_of.get('long', '').lower(), set()
    for r in rows:
        if not r[1].lower().startswith('bought'):
            continue
        label, short = r[2].lower(), r[0].split(':')[0].strip().lower()
        known = bool(label) and 'todo' not in label
        if not known:
            warns.append('no seller label for %s' % r[0])
        elif me and label == me.lower():
            warns.append('%s is marked bought but carries your own label' % r[0])
        else:
            sellers.add(label)
        if short not in long_l or (known and label not in long_l):
            warns.append('Long does not name %s with its seller label' % r[0])
    count = 'distinct other sellers: %d (%s)' % (len(sellers), ', '.join(sorted(sellers)) or 'none')
    if need is None:
        notes.append(count + '; no rule number given, count only')
    elif len(sellers) < need:
        fails.append(count + '; you said the rule needs %d' % need)
    else:
        notes.append(count + '; meets the %d you gave' % need)
    todos = [ln.strip() for ln in text.splitlines() if 'TODO' in ln]
    return fails, warns, notes, todos


def report(fails, warns, notes, todos):
    for tag, items in (('FAIL', fails), ('WARN', warns), ('ok', notes), ('TODO', todos)):
        for it in items:
            print('%-4s %s' % (tag, it))
    if fails:
        print('RESULT: FIX %d problem(s)' % len(fails))
    elif todos:
        print('RESULT: NOT READY, %d TODO line(s) left' % len(todos))
    elif warns:
        print('RESULT: PASS WITH %d WARNING(S)' % len(warns))
    else:
        print('RESULT: PASS')
    return 1 if fails or todos else 0


def _doc(short_n=45, seller2='dbakhru', todo=False, credit=True, extra=()):
    w = lambda n: ' '.join(['word'] * n)
    named = ' Roamie by sharanya36 and Current Weather Data by dbakhru' if credit else ''
    return '\n'.join([
        '# Demo', '## Tagline', 'Plan a snow day in one message',
        '## Short (50 words)', w(short_n),
        '## Medium (150 words)', w(140),
        '## Long (400 words)', w(300) + named,
        '## Built versus bought',
        '| Component | Source | Seller label | Role | Verified |',
        '|---|---|---|---|---|',
        '| Voting step | built | my_label | group vote | real run |',
        '| Roamie | bought | sharanya36 | day plan | %s |' % ('TODO' if todo else 'real run'),
        '| Current Weather Data: live METAR | bought | %s | conditions | real run |' % seller2,
        '## Limits', '- Needs both agents online.',
    ] + list(extra))


def selftest():
    over = ['### Pitch (limit: 5 words)', 'one two three four five six']
    exact = ['### Blurb (limit: 20 chars)', 'exactly twenty chars']
    cases = [
        ('clean', _doc(), None, 2, (0, 0, 0)),
        ('short over limit', _doc(short_n=58), None, 2, (1, 0, 0)),
        ('one seller, rule 2', _doc(seller2='sharanya36'), None, 2, (1, 0, 0)),
        ('one seller, no rule number', _doc(seller2='sharanya36'), None, None, (0, 0, 0)),
        ('TODO left', _doc(todo=True), None, 2, (0, 0, 1)),
        ('bought not named in Long', _doc(credit=False), None, 2, (0, 2, 0)),
        ('form field over', _doc(extra=over), None, 2, (1, 0, 0)),
        ('char limit exactly met', _doc(extra=exact), None, 2, (0, 0, 0)),
        ('own label marked bought', _doc(), 'dbakhru', 2, (1, 1, 0)),
    ]
    ok = 0
    for name, text, me, need, want in cases:
        f, w, _, t = check(text, me, need)
        got = (len(f), len(w), len(t))
        ok += got == want
        print('%s %s (fail, warn, todo) got=%s want=%s' % ('ok  ' if got == want else 'FAIL', name, got, want))
    print('selftest %d/%d' % (ok, len(cases)))
    return 0 if ok == len(cases) else 1


def main():
    ap = argparse.ArgumentParser(description='Check a submission write-up offline.')
    ap.add_argument('file', nargs='?', help='SUBMISSION.md, or - for stdin')
    ap.add_argument('--me', help='your own seller label')
    ap.add_argument('--sellers', type=int, help='distinct other sellers your rules need')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.file:
        ap.error('give a file, - for stdin, or --selftest')
    if a.file == '-':
        text = sys.stdin.read()
    else:
        with open(a.file, encoding='utf-8') as fh:
            text = fh.read()
    return report(*check(text, a.me, a.sellers))


if __name__ == '__main__':
    sys.exit(main())
