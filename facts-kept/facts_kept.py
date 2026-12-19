#!/usr/bin/env python3
# facts_kept.py: did a rewrite, translation or summary keep the facts?
# Pulls links, emails, {tokens}, codes and numbers (dates and times included)
# from SOURCE and OUTPUT, then prints MISSING, ADDED and 'N of M kept'.
# Standard library only, no network. Author: AVemmos.
import argparse, json, re, sys

URL = re.compile(r'https?://[^\s<>"]+')
EMAIL = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+')
TOKEN = re.compile(r'\{\{[\w.:|-]+\}\}|\{[\w.:|-]+\}')
CODE = re.compile(r'\b(?=[A-Za-z0-9]*\d)(?=[A-Za-z0-9]*[A-Za-z])[A-Za-z0-9]+\b')
UNIT = re.compile(r'\d+[A-Za-z]{1,3}$')
NUM = re.compile(r'\d+(?:[.,:/-]\d+)*')
KINDS = ('link', 'email', 'token', 'code', 'number', 'term')


def extract(text):
    # distinct (kind, value) facts; each match is blanked so it is not read twice
    found = []

    def grab(rx, kind, text, clean=None):
        def sub(m):
            v = clean(m.group(0)) if clean else m.group(0)
            if v is None:
                return m.group(0)
            found.append((kind, v))
            return ' '
        return rx.sub(sub, text)

    text = grab(URL, 'link', text, lambda v: v.rstrip(".,;:!?)]'"))
    text = grab(EMAIL, 'email', text)
    text = grab(TOKEN, 'token', text)
    text = grab(CODE, 'code', text, lambda v: None if UNIT.match(v) else v)
    grab(NUM, 'number', text)
    return list(dict.fromkeys(found))


def compare(source, output, keep=(), maps=(), digits=False):
    # keep: terms that must appear as written. maps: (old, new) pairs you accept.
    def key(f):
        if digits and f[0] == 'number':
            return ('number', re.sub(r'\D', '', f[1]))
        return f

    src, out = extract(source), extract(output)
    values = {f[1] for f in src}
    mapped, allowed, terms = set(), set(), []
    for old, new in [(t, t) for t in keep] + list(maps):
        hit = new in output
        if hit:
            allowed.update(key(f) for f in extract(new))
        if old in values:
            if hit:
                mapped.add(old)
        else:
            terms.append((('term', old), hit))
    out_keys = {key(f) for f in out}
    src_keys = {key(f) for f in src}
    kept = [f for f in src if key(f) in out_keys or f[1] in mapped]
    missing = [f for f in src if f not in kept]
    kept += [t for t, hit in terms if hit]
    missing += [t for t, hit in terms if not hit]
    added = [f for f in out if key(f) not in src_keys and key(f) not in allowed]
    r = {'kept': kept, 'missing': missing, 'added': added,
         'total': len(kept) + len(missing),
         'match': 'digits-only numbers' if digits else 'exact match'}
    count = {}
    for kind, _ in kept + missing:
        count[kind] = count.get(kind, 0) + 1
    detail = ', '.join('%s %d' % (k, count[k]) for k in KINDS if k in count)
    r['proof'] = 'FACTS KEPT: %d of %d (%s) | missing %d | added %d | %s, facts_kept.py' % (
        len(kept), r['total'], detail or 'no facts found', len(missing), len(added), r['match'])
    return r


def report(r):
    lines = []
    for name in ('missing', 'added'):
        lines.append('%s (%d):' % (name.upper(), len(r[name])))
        lines += ['  %-6s %s' % f for f in r[name]] or ['  none']
    return '\n'.join(lines + [r['proof']])


def read(path):
    if path == '-':
        return sys.stdin.read()
    with open(path, encoding='utf-8') as fh:
        return fh.read()


def selftest():
    src = ('Flight UA 212 leaves gate B12 on 2025-12-18 at 9:40am. Fare $1,500.50, 30% off. '
           'Check in at https://example.com/checkin?id=7. Mail help@example.com with {booking_code}.')
    good = ('El vuelo UA 212 sale de la puerta B12 el 2025-12-18 a las 9:40. Tarifa 1,500.50 $, '
            '30 % menos. Registro: https://example.com/checkin?id=7. Escribe a help@example.com '
            'con {booking_code}.')
    bad = ('Flight UA 212 leaves gate B21 on 18 December 2025 at 9:40. Fare 1.500,50, about 35% off. '
           'Check in at https://example.com/check-in. Mail help@example.com.')
    size = lambda r: (len(r['kept']), len(r['missing']), len(r['added']))
    g, b = compare(src, good), compare(src, bad)
    d = compare(src, bad, digits=True)
    m = compare(src, bad, maps=[('2025-12-18', '18 December 2025')])
    k = compare(src, bad, keep=['UA 212', 'Chicago'])
    checks = [
        ('finds 9 facts in the sample', len(extract(src)) == 9),
        ('faithful translation: 9 kept, 0 missing, 0 added', size(g) == (9, 0, 0)),
        ('careless rewrite: 3 kept, 6 missing, 6 added', size(b) == (3, 6, 6)),
        ('swapped code B12 -> B21 is caught',
         ('code', 'B12') in b['missing'] and ('code', 'B21') in b['added']),
        ('dropped {placeholder} is caught', ('token', '{booking_code}') in b['missing']),
        ('--digits accepts 1,500.50 as 1.500,50', size(d) == (4, 5, 5)),
        ('--map accepts a reworded date', size(m) == (4, 5, 4)),
        ('--keep terms are counted',
         size(k) == (4, 7, 6) and ('term', 'Chicago') in k['missing']),
        ('units stay numbers: 9am, 20x, 3rd',
         extract('9am, 20x, 3rd') == [('number', '9'), ('number', '20'), ('number', '3')]),
        ('trailing full stop is not part of a link',
         extract('See https://example.com/a.') == [('link', 'https://example.com/a')]),
        ('proof line', g['proof'].startswith(
            'FACTS KEPT: 9 of 9 (link 1, email 1, token 1, code 1, number 5)')),
        ('no facts is 0 of 0', compare('hello', 'hola')['total'] == 0),
    ]
    for name, ok in checks:
        print(('ok   ' if ok else 'FAIL ') + name)
    passed = sum(1 for _, ok in checks if ok)
    print('%d/%d' % (passed, len(checks)))
    return 0 if passed == len(checks) else 1


def main(argv=None):
    p = argparse.ArgumentParser(description='Check that OUTPUT kept the facts of SOURCE.')
    p.add_argument('source', nargs='?', help='file with the original text, or - for stdin')
    p.add_argument('output', nargs='?', help='file with the rewritten text')
    p.add_argument('--keep', action='append', default=[], metavar='TERM')
    p.add_argument('--map', action='append', default=[], metavar='OLD=>NEW')
    p.add_argument('--digits', action='store_true', help='compare numbers by digits only')
    p.add_argument('--strict', action='store_true', help='exit 1 on ADDED too')
    p.add_argument('--json', action='store_true')
    p.add_argument('--selftest', action='store_true')
    a = p.parse_args(argv)
    if a.selftest:
        return selftest()
    if not (a.source and a.output):
        p.error('give SOURCE and OUTPUT files, or --selftest')
    maps = []
    for item in a.map:
        if '=>' not in item:
            p.error('--map needs OLD=>NEW')
        old, new = item.split('=>', 1)
        maps.append((old.strip(), new.strip()))
    r = compare(read(a.source), read(a.output), a.keep, maps, a.digits)
    print(json.dumps(r, ensure_ascii=False, indent=1) if a.json else report(r))
    return 1 if r['missing'] or (a.strict and r['added']) else 0


if __name__ == '__main__':
    sys.exit(main())
