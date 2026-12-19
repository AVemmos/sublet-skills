#!/usr/bin/env python3
'''swap_check.py - distinct other sellers before and after a component swap.
Standard library only, no network, writes no files. Author: AVemmos
Usage: python3 swap_check.py components.json [--need N]
       python3 swap_check.py --selftest
Exit 0 = report printed (whatever the count says), 2 = input could not be used.'''
import json
import sys


def norm(label):
    return str(label or '').strip().lstrip('@').strip().lower()


def analyse(data, need=None):
    me, warn = norm(data.get('me')), []
    if need is None:
        need = data.get('need')
    assumed = need is None
    need = 2 if assumed else int(need)
    if not me:
        warn.append('your own label (me) is empty, so your own parts may be counted as bought.')
    before, after, bought, kept, adds, seen = set(), set(), set(), set(), [], set()
    for i, c in enumerate(data.get('components') or [], 1):
        name = str(c.get('name') or '').strip() or 'component %d' % i
        seller = norm(c.get('seller'))
        status = str(c.get('status') or 'keep').strip().lower()
        if name.lower() in seen:
            warn.append('%s is listed twice.' % name)
        seen.add(name.lower())
        if status not in ('keep', 'drop', 'add'):
            warn.append('%s: unknown status %r, treated as keep.' % (name, status))
            status = 'keep'
        if not seller:
            warn.append('%s: no seller label, not counted. Copy it from the listing.' % name)
            continue
        if seller == me:
            continue
        bought.add(seller)
        if status != 'add':
            before.add(seller)
        if status != 'drop':
            after.add(seller)
        if status == 'keep':
            kept.add(seller)
        if status == 'add':
            adds.append((name, seller))
    for name, seller in adds:
        if seller in kept:
            warn.append('%s is from %s, a seller already in the build: it does not add a seller.' % (name, seller))
    return {'need': need, 'assumed': assumed, 'before': sorted(before), 'after': sorted(after),
            'bought': sorted(bought), 'lost': sorted(before - after), 'gained': sorted(after - before), 'warn': warn}


def report(r):
    n = r['need']
    src = 'ASSUMED 2, no number given' if r['assumed'] else 'your input'
    out = ['Compared against: %d other sellers (%s)' % (n, src)]
    for key, title in (('before', 'Before swap, in build'), ('after', 'After swap, in build'),
                       ('bought', 'After swap, bought (used or not)')):
        s = r[key]
        verdict = 'meets %d' % n if len(s) >= n else 'BELOW %d' % n
        out.append('%s: %d [%s] %s' % (title, len(s), ', '.join(s) or '-', verdict))
    out.append('Sellers leaving the build: ' + (', '.join(r['lost']) or 'none'))
    out.append('Sellers joining the build: ' + (', '.join(r['gained']) or 'none'))
    if len(r['after']) < n <= len(r['bought']):
        out.append('NOTE: the build is below your number but your purchases are not. Whether a bought, '
                   'unused component counts is a rules question: ask an organiser.')
    out += ['WARNING: ' + w for w in r['warn']]
    out.append('This is a count of labels, not a rule verdict. Compare it with the official wording.')
    return '\n'.join(out)


def selftest():
    def run(comps, need=None):
        rows = [dict(zip(('name', 'seller', 'status'), c)) for c in comps]
        return analyse({'me': 'Me', 'components': rows}, need)
    ok = []
    r = run([('A', 's1', 'keep'), ('B', 's2', 'drop'), ('C', 's3', 'add'), ('Mine', 'me', 'keep')])
    ok.append((r['before'], r['after'], r['bought']) == (['s1', 's2'], ['s1', 's3'], ['s1', 's2', 's3']))
    ok.append(r['lost'] == ['s2'] and r['gained'] == ['s3'] and r['assumed'] and r['need'] == 2)
    r = run([('A', 's1', 'keep'), ('B', 's2', 'drop'), ('C', 'S1', 'add')])
    ok.append(r['after'] == ['s1'] and any('does not add' in w for w in r['warn']))
    ok.append('BELOW 2' in report(r) and 'NOTE' in report(r))
    r = run([('A', ' @S1 ', 'keep'), ('B', 's1', 'add')])
    ok.append(r['bought'] == ['s1'])
    r = run([('A', '', 'keep'), ('B', 's2', 'swap')])
    ok.append(r['after'] == ['s2'] and len(r['warn']) == 2)
    r = run([('A', 's1', 'keep')], need='3')
    ok.append(r['need'] == 3 and not r['assumed'])
    r = run([('Need-to-Know Redactor', 'n1', 'keep'), ('Composer: plan, credits and check', 't1', 'add')])
    ok.append(r['after'] == ['n1', 't1'] and not r['warn'])
    r = run([('A', 's1', 'keep'), ('a', 's2', 'add')])
    ok.append(any('twice' in w for w in r['warn']))
    print('selftest %d/%d' % (sum(ok), len(ok)))
    return 0 if all(ok) else 1


def main(argv):
    if '--selftest' in argv:
        return selftest()
    need, paths, i = None, [], 0
    while i < len(argv):
        a = argv[i]
        if a == '--need' and i + 1 < len(argv):
            need, i = argv[i + 1], i + 1
        elif a.startswith('--need='):
            need = a.split('=', 1)[1]
        else:
            paths.append(a)
        i += 1
    if len(paths) != 1:
        print(__doc__)
        return 2
    try:
        with open(paths[0], encoding='utf-8') as f:
            r = analyse(json.load(f), need)
    except (OSError, ValueError, AttributeError, TypeError) as e:
        print('Could not use the input: %s' % e)
        return 2
    print(report(r))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
