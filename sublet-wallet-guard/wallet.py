#!/usr/bin/env python3
# SUBLET Wallet Guard: local purchase ledger. Standard library only, no network.
# Author: AVemmos
# Usage: wallet.py {init,set,check,add,remove,status,credits} [--file F] | wallet.py --selftest
import argparse, contextlib, io, json, os, sys, tempfile
from datetime import datetime

DEFAULT = 'sublet_wallet.json'
NL = chr(10)


def tidy(s):
    return ' '.join(str(s or '').split())


def norm(s):
    return tidy(s).lower()


def num(x):
    x = float(x)
    if not 0 <= x < 1e9:
        raise ValueError('must be 0 or more')
    return int(x) if x == int(x) else round(x, 2)


def fmt(x):
    return str(int(x)) if x == int(x) else '%.2f' % x


def clean(d):
    out, raw = [], d.get('purchases')
    for p in raw if isinstance(raw, list) else []:
        try:
            out.append({'name': tidy(p['name']), 'seller': tidy(p['seller']), 'price': num(p['price']),
                        'at': str(p.get('at', '')), 'note': str(p.get('note', ''))})
        except Exception:
            print('warning: skipped a malformed purchase entry', file=sys.stderr)
    d['purchases'] = out
    for k in ('budget', 'need'):
        try:
            d[k] = None if d.get(k) is None else num(d[k])
        except Exception:
            d[k] = None
    d['me'] = tidy(d.get('me'))
    return d


def load(path):
    if not os.path.exists(path):
        sys.exit('No ledger at %s. Start one: wallet.py init [--budget N] [--me LABEL] [--need N]' % path)
    try:
        with open(path, encoding='utf-8') as f:
            d = json.load(f)
    except (OSError, ValueError) as e:
        sys.exit('Cannot read %s: %s' % (path, e))
    if not isinstance(d, dict) or d.get('kind') != 'sublet-wallet':
        sys.exit('%s is not a Wallet Guard ledger. Pass --file with another name.' % path)
    return clean(d)


def save(path, d):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(d, f, indent=1)
        f.write(NL)


def totals(d):
    spent = round(sum(p['price'] for p in d['purchases']), 2)
    sellers = {}
    for p in d['purchases']:
        k = norm(p['seller'])
        if k and k != norm(d['me']):
            sellers.setdefault(k, p['seller'])
    left = None if d['budget'] is None else round(d['budget'] - spent, 2)
    return spent, left, sellers


def card(d, name, seller, price):
    spent, left, sellers = totals(d)
    s, n = norm(seller), len(sellers)
    dup = any(norm(p['name']) == norm(name) for p in d['purchases'])
    over = left is not None and price > left
    if not s:
        who = 'seller not given: look it up before buying'
    elif s == norm(d['me']):
        who = 'your own label: not counted as another seller'
    elif s in sellers:
        who = 'seller already in your ledger: other sellers stay at %d' % n
    else:
        who = 'NEW seller: other sellers go %d -> %d' % (n, n + 1)
    lines = ['BUY CARD  %s (%s)  price %s' % (name, seller or '?', fmt(price))]
    if left is None:
        lines.append('  no budget set; spent so far %s' % fmt(spent))
    elif over:
        lines.append('  OVER BUDGET by %s (%s left of %s)' % (fmt(round(price - left, 2)), fmt(left), fmt(d['budget'])))
    else:
        lines.append('  fits: %s left of %s after buying' % (fmt(round(left - price, 2)), fmt(d['budget'])))
    lines.append('  ' + who)
    if dup:
        lines.append('  ALREADY IN LEDGER under this name: buying again pays twice')
    return lines, over, dup


def status(d):
    spent, left, sellers = totals(d)
    out = ['%-3s %-34s %-18s %6s' % ('#', 'listing', 'seller', 'price')]
    for i, p in enumerate(d['purchases'], 1):
        out.append('%-3d %-34s %-18s %6s' % (i, p['name'][:34], (p['seller'] or '?')[:18], fmt(p['price'])))
    if not d['purchases']:
        out.append('    (nothing recorded yet)')
    out.append('spent %s' % fmt(spent) + ('; no budget set' if left is None
                                          else ' of %s; %s left' % (fmt(d['budget']), fmt(left))))
    if left is not None and left < 0:
        out.append('OVER BUDGET by %s' % fmt(-left))
    out.append('distinct other sellers: %d%s' % (len(sellers), ' (%s)' % ', '.join(sellers.values()) if sellers else ''))
    if d['need'] is None:
        out.append('rule number: not given, so no comparison is made')
    else:
        short = d['need'] - len(sellers)
        out.append('your rule number %s: %s. A count of labels, not a rule verdict.'
                   % (fmt(d['need']), 'reached by count' if short <= 0 else '%s short' % fmt(short)))
    return out


def credits(d):
    out = ['## Credits', '', 'Built by %s.' % (d['me'] or 'TODO: your seller label'), '']
    seen, rows = set(), []
    for p in d['purchases']:
        key = (norm(p['name']), norm(p['seller']))
        if key not in seen and not (d['me'] and key[1] == norm(d['me'])):
            seen.add(key)
            rows.append('- %s, built by %s' % (p['name'], p['seller'] or 'TODO: seller label'))
    if not rows:
        return out + ['No components bought on SUBLET yet.']
    return out + ['Bought on SUBLET (delete any line you did not use):'] + rows


def selftest():
    def run(*x):
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                rc = main(list(x))
        except SystemExit as e:
            rc = e.code if isinstance(e.code, int) else 1
        return rc, buf.getvalue()
    t = []
    with tempfile.TemporaryDirectory() as tmp:
        f = os.path.join(tmp, 'w.json')
        F = ['--file', f]
        t.append(run('init', '--budget', '10', '--me', 'me_label', *F)[0] == 0)
        t.append(run('init', *F)[0] == 1)
        t.append(run('check', '--name', 'A', '--seller', 's1', '--price', '4', *F)[0] == 0)
        run('add', '--name', 'A', '--seller', 'S1', '--price', '4', *F)
        t.append(run('add', '--name', 'a', '--seller', 's1', '--price', '4', *F)[0] == 2)
        t.append(run('check', '--name', 'B', '--seller', 's2', '--price', '7', *F)[0] == 2)
        run('add', '--name', 'B', '--seller', 's1 ', '--price', '1', *F)
        run('add', '--name', 'Mine', '--seller', 'ME_LABEL', '--price', '0', *F)
        out = run('status', *F)[1]
        t.append('spent 5 of 10; 5 left' in out)
        t.append('distinct other sellers: 1 (S1)' in out)
        t.append('not given' in out)
        run('set', '--need', '2', *F)
        t.append('1 short' in run('status', *F)[1])
        with open(f, encoding='utf-8') as h:
            d = json.load(h)
        d['purchases'] += ['junk', {'name': 'x'}]
        save(f, d)
        t.append('spent 5 of 10' in run('status', *F)[1])
        out = run('credits', *F)[1]
        t.append('A, built by S1' in out and 'Mine' not in out)
        t.append(run('remove', '--name', 'B', *F)[0] == 0)
    print('selftest: %d/%d passed' % (sum(t), len(t)))
    return 0 if all(t) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description='SUBLET Wallet Guard ledger')
    ap.add_argument('--selftest', action='store_true')
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument('--file', default=DEFAULT)
    sub = ap.add_subparsers(dest='cmd')
    for c in ('init', 'set'):
        s = sub.add_parser(c, parents=[common])
        s.add_argument('--budget', type=num)
        s.add_argument('--me')
        s.add_argument('--need', type=num)
        s.add_argument('--force', action='store_true')
    for c in ('check', 'add'):
        s = sub.add_parser(c, parents=[common])
        s.add_argument('--name', required=True)
        s.add_argument('--seller', default='')
        s.add_argument('--price', type=num, required=True)
        s.add_argument('--note', default='')
        s.add_argument('--again', action='store_true')
    sub.add_parser('remove', parents=[common]).add_argument('--name', required=True)
    sub.add_parser('status', parents=[common])
    sub.add_parser('credits', parents=[common])
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if not a.cmd:
        ap.print_help()
        return 1
    if a.cmd == 'init':
        if os.path.exists(a.file):
            if not a.force:
                sys.exit('%s already exists. Use status to continue with it, init --force to start over, '
                         'or --file other.json.' % a.file)
            load(a.file)
        d = clean({'kind': 'sublet-wallet', 'budget': a.budget, 'need': a.need, 'me': a.me, 'purchases': []})
    else:
        d = load(a.file)
    if a.cmd == 'set':
        for k in ('budget', 'need', 'me'):
            if getattr(a, k) is not None:
                d[k] = getattr(a, k)
        d = clean(d)
    elif a.cmd in ('check', 'add'):
        name, seller = tidy(a.name), tidy(a.seller)
        lines, over, dup = card(d, name, seller, a.price)
        if a.cmd == 'check':
            print(NL.join(lines + ['Nothing was bought or recorded.']))
            return 2 if over or dup else 0
        if dup and not a.again:
            print('Not recorded: %s is already in the ledger. If it really was bought twice, add --again.' % name)
            return 2
        d['purchases'].append({'name': name, 'seller': seller, 'price': a.price,
                               'at': datetime.now().strftime('%Y-%m-%d %H:%M'), 'note': a.note})
        print('Recorded: %s (%s) price %s' % (name, seller or '?', fmt(a.price)))
        if over:
            print('warning: this purchase is over the budget you set')
    elif a.cmd == 'remove':
        hits = [i for i, p in enumerate(d['purchases']) if norm(p['name']) == norm(a.name)]
        if not hits:
            sys.exit('No purchase named %s in the ledger.' % a.name)
        gone = d['purchases'].pop(hits[-1])
        print('Removed from the ledger (this refunds nothing): %s' % gone['name'])
    elif a.cmd == 'credits':
        print(NL.join(credits(d)))
        return 0
    if a.cmd != 'status':
        save(a.file, d)
    print(NL.join(status(d)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
