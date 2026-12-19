#!/usr/bin/env python3
'''fakedata.py: seeded, clearly fictional test data. Standard library, no network.
Emails on example.com, phones 555-01xx, SSN area 000, ZIP prefix 000. Author: AVemmos'''
import argparse, csv, io, json, random, re, sys

FIRST = ['Maya', 'Jordan', 'Priya', 'Omar', 'Lena', 'Mateo', 'Aiko', 'Noor', 'Felix', 'Zara', 'Kofi', 'Ines']
LAST = ['Pinewhistle', 'Frostwick', 'Mittenby', 'Larchmoor', 'Cocoaberry', 'Snowbury',
        'Quillfrost', 'Tinselworth', 'Hollyquist', 'Gingerfell', 'Sledgewick', 'Icelby']
STREET = ['Mitten', 'Gumdrop', 'Tinsel', 'Cocoa', 'Icicle', 'Lantern']
TOWN = ['Frostholm', 'Pinewick', 'Snowmere', 'Emberton']
AREA = ['202', '312', '412', '415', '617']
CARDS = ['4111 1111 1111 1111', '4242 4242 4242 4242', '5555 5555 5555 4444']
ISSUES = [('Charged twice', 'I was charged twice'), ('Late delivery', 'My parcel is five days late'),
          ('Refund request', 'I would like a refund'), ('Wrong item', 'The wrong size arrived')]
ITEMS = [('Snow shovel', 2450), ('Wool socks', 899), ('Cocoa tin', 1275), ('Sled wax', 640)]
TYPES = {'name': 'name', 'customer': 'name', 'email': 'email', 'phone': 'phone', 'ssn': 'ssn',
         'address': 'address', 'billing_address': 'address', 'card': 'card', 'order_id': 'order_id'}


def person(r, i):
    f, l = r.choice(FIRST), r.choice(LAST)
    return {'id': 'P%04d' % (i + 1), 'name': f + ' ' + l,
            'email': '%s.%s%d@example.com' % (f.lower(), l.lower(), i + 1),
            'phone': '(%s) 555-01%02d' % (r.choice(AREA), r.randrange(100)),
            'ssn': '000-%02d-%04d' % (r.randrange(1, 100), r.randrange(1, 10000)),
            'address': '%d %s %s, %s, %s 000%02d' % (
                r.randrange(100, 9999), r.choice(STREET), r.choice(['St', 'Ave', 'Rd']),
                r.choice(TOWN), r.choice(['PA', 'CA', 'NY', 'WA']), r.randrange(1, 100))}


def ticket(r, i):
    p = person(r, i)
    subject, line = r.choice(ISSUES)
    order = 'AB%05d' % r.randrange(100000)
    body = 'My name is %s. %s. It is order #%s. Email me at %s or call %s.' % (
        p['name'], line, order, p['email'], p['phone'])
    return {'ticket_id': 'T-%04d' % (i + 1), 'name': p['name'], 'email': p['email'],
            'phone': p['phone'], 'order_id': order, 'subject': subject, 'body': body}


def invoice(r, i):
    p = person(r, i)
    lines, total = [], 0
    for item, cents in r.sample(ITEMS, r.randint(1, 3)):
        q = r.randint(1, 4)
        total += q * cents
        lines.append({'item': item, 'qty': q, 'unit_price': cents / 100, 'amount': q * cents / 100})
    return {'invoice_no': 'INV-%05d' % (i + 1), 'date': '2025-12-%02d' % r.randint(1, 28),
            'customer': p['name'], 'email': p['email'], 'billing_address': p['address'],
            'lines': lines, 'total': total / 100, 'card': r.choice(CARDS)}


def member(r, i):
    p = person(r, i)
    return {'member_id': 'M%03d' % (i + 1), 'name': p['name'], 'email': p['email'], 'phone': p['phone'],
            'role': r.choice(['member', 'treasurer', 'president']),
            'access': r.choice(['Drive(view)', 'Drive(edit)', 'Instagram(admin)']),
            'joined': '20%d-09-01' % r.randint(21, 25), 'status': r.choice(['active', 'active', 'graduated'])}


MAKERS = {'people': person, 'tickets': ticket, 'invoices': invoice, 'members': member}


def make(kind, n, seed):
    r = random.Random('%s:%s' % (kind, seed))
    return [MAKERS[kind](r, i) for i in range(n)]


def dirty(recs):
    recs[1]['email'] = recs[1]['email'].replace('@', '-at-')
    k = list(recs[2])[1]
    recs[2][k] = ''
    recs.append(dict(recs[0]))
    return ['row 2: invalid email (no @)', 'row 3: empty ' + k,
            'row %d: exact duplicate of row 1' % len(recs)]


def planted(recs):
    seen, out = set(), []
    for rec in recs:
        for k, v in rec.items():
            if k in TYPES and v and v not in seen:
                seen.add(v)
                out.append({'type': TYPES[k], 'value': v})
    return out


def leaks(key, text):
    low = text.lower()
    return [p for p in key if p['value'].lower() in low]


def flat(rec):
    out = {}
    for k, v in rec.items():
        if isinstance(v, list):
            v = '; '.join('%d x %s' % (x['qty'], x['item']) for x in v)
        elif isinstance(v, float):
            v = '%.2f' % v
        out[k] = v
    return out


def render(recs, fmt, kind):
    if fmt == 'json':
        return json.dumps(recs, indent=2)
    rows = [flat(x) for x in recs]
    if fmt == 'csv':
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
        return buf.getvalue().rstrip('\n')
    if kind == 'tickets':
        return '\n\n'.join(x['body'] for x in rows)
    return '\n\n'.join('\n'.join('%s: %s' % kv for kv in x.items()) for x in rows)


def selftest():
    P = make('people', 200, 3)
    inv = make('invoices', 50, 3)
    t = [('same seed, same data', make('tickets', 5, 7) == make('tickets', 5, 7)),
         ('new seed, new data', make('people', 5, 7) != make('people', 5, 8)),
         ('emails on example.com', all(p['email'].endswith('@example.com') for p in P)),
         ('emails unique', len({p['email'] for p in P}) == 200),
         ('phones 555-01xx', all(re.fullmatch(r'\(\d{3}\) 555-01\d\d', p['phone']) for p in P)),
         ('ssn area 000', all(re.fullmatch(r'000-(?!00)\d\d-(?!0000)\d{4}', p['ssn']) for p in P)),
         ('zip prefix 000', all(re.search(r' 000\d\d$', p['address']) for p in P)),
         ('invoice totals add up', all(round(sum(x['amount'] for x in v['lines']), 2) == v['total'] for v in inv)),
         ('cards are listed test numbers', all(v['card'] in CARDS for v in inv))]
    fmt_ok = True
    for k in MAKERS:
        recs = make(k, 6, 5)
        rows = list(csv.DictReader(io.StringIO(render(recs, 'csv', k))))
        key = planted(recs)
        fmt_ok = (fmt_ok and len(rows) == 6 and json.loads(render(recs, 'json', k)) == recs
                  and len(leaks(key, render(recs, 'text', k))) == len(key))
    t.append(('csv, json and text hold every planted value', fmt_ok))
    t.append(('check: nothing left after full removal', leaks(planted(P[:5]), 'all [REMOVED]') == []))
    d = make('members', 4, 2)
    notes = dirty(d)
    t.append(('dirty plants 3 defects', len(d) == 5 and len(notes) == 3 and d[4] == d[0] and '@' not in d[1]['email']))
    for name, ok in t:
        print('%s  %s' % ('PASS' if ok else 'FAIL', name))
    good = sum(1 for _, ok in t if ok)
    print('%d/%d' % (good, len(t)))
    return 0 if good == len(t) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description='Seeded, clearly fictional test data. Put the kind first.')
    ap.add_argument('kind', nargs='?', choices=list(MAKERS) + ['check'])
    ap.add_argument('files', nargs='*', help='for check: KEY.json REDACTED.txt')
    ap.add_argument('--n', type=int, default=5)
    ap.add_argument('--seed', default='1')
    ap.add_argument('--format', choices=['json', 'csv', 'text'], default='json')
    ap.add_argument('--key', help='write the answer key (planted values, defects) to this file')
    ap.add_argument('--dirty', action='store_true', help='plant 3 known data-quality defects')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if a.kind == 'check':
        if len(a.files) != 2:
            ap.error('check needs KEY.json and REDACTED.txt')
        with open(a.files[0], encoding='utf-8') as f:
            key = json.load(f)['planted']
        with open(a.files[1], encoding='utf-8') as f:
            left = leaks(key, f.read())
        for p in left:
            print('STILL PRESENT %s: %s' % (p['type'], p['value']))
        print('%d of %d planted values removed, %d still present' % (len(key) - len(left), len(key), len(left)))
        return 1 if left else 0
    if not a.kind:
        ap.error('choose a kind first, or use --selftest')
    if not 1 <= a.n <= 500 or (a.dirty and a.n < 3):
        ap.error('--n must be 1 to 500 (3 or more with --dirty)')
    recs = make(a.kind, a.n, a.seed)
    notes = dirty(recs) if a.dirty else []
    if a.key:
        with open(a.key, 'w', encoding='utf-8') as f:
            json.dump({'kind': a.kind, 'seed': a.seed, 'n': a.n,
                       'planted': planted(recs), 'defects': notes}, f, indent=2)
    for line in notes:
        print('planted defect, data ' + line, file=sys.stderr)
    print(render(recs, a.format, a.kind))
    return 0


if __name__ == '__main__':
    sys.exit(main())
