#!/usr/bin/env python3
# SUBLET Ledger: totals for what you bought and sold on SUBLET.
# Standard library only, no network. Author: AVemmos
import json
import os
import re
import sys

MARK = '<!-- sublet-ledger -->'
STATUSES = ('in build', 'tried', 'unused')
BS, NL = chr(92), chr(10)


def esc(v):
    s = ' '.join(str('' if v is None else v).split())
    for ch in BS + '|*`<':
        s = s.replace(ch, BS + ch)
    return re.sub('(?<![A-Za-z0-9])_|_(?![A-Za-z0-9])', lambda m: BS + '_', s) or '-'


def num(v):
    if isinstance(v, str):
        try:
            v = float(v)
        except ValueError:
            return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v or v < 0 or v == float('inf'):
        return None
    return v if isinstance(v, int) else (int(v) if v.is_integer() else round(v, 2))


def f(n):
    return ('%.2f' % n).rstrip('0').rstrip('.') if isinstance(n, float) else str(n)


def names(d):
    return ' (' + ', '.join(esc(v) for v in sorted(d.values(), key=str.lower)) + ')' if d else ''


def rows(d, key, warn):
    out = d.get(key)
    if out is None:
        return []
    if not isinstance(out, list):
        warn.append('%s is not a list; ignored.' % key)
        return []
    good = []
    for i, r in enumerate(out, 1):
        if isinstance(r, dict) and str(r.get('name') or '').strip():
            good.append(r)
        else:
            warn.append('%s entry %d has no name or is not an object; skipped.' % (key, i))
    return good


def build(d):
    warn, L = [], [MARK]
    if not isinstance(d, dict):
        d = {}
        warn.append('File is not a JSON object; nothing read.')
    me = str(d.get('me') or '').strip()
    if not me:
        warn.append('Your seller label (me) is missing, so your own listings cannot be told apart.')
    L += ['# SUBLET ledger' + (' for ' + esc(me) if me else ''), '', '## Bought', '']
    seen, sellers, inbuild = set(), {}, {}
    spent = unknown = counted = 0
    bought = rows(d, 'bought', warn)
    if bought:
        L += ['| Listing | Seller | Paid | Status | Connect |', '|---|---|---|---|---|']
    for r in bought:
        name, seller = str(r['name']).strip(), str(r.get('seller') or '').strip()
        key = (name.lower(), seller.lower())
        if key in seen:
            warn.append('%s is listed twice under bought; counted once.' % name)
            continue
        seen.add(key)
        st = str(r.get('status') or '').strip().lower()
        st = st if st in STATUSES else 'not stated'
        paid = num(r.get('paid'))
        own = bool(me) and seller.lower() == me.lower()
        if own:
            warn.append('%s carries your own label; left out of spend and seller count.' % name)
        else:
            counted += 1
            if paid is None:
                unknown += 1
                warn.append('%s has no price paid; spend is a minimum.' % name)
            else:
                spent += paid
            if seller:
                sellers.setdefault(seller.lower(), seller)
                if st == 'in build':
                    inbuild.setdefault(seller.lower(), seller)
            else:
                warn.append('%s has no seller label; not in the seller count.' % name)
        L.append('| %s | %s%s | %s | %s | %s |' % (
            esc(name), esc(seller), ' (you)' if own else '',
            '?' if paid is None else f(paid), st, esc(r.get('connect'))))
    if not bought:
        L.append('Nothing recorded yet.')
    L += ['', '- Spent: %s%s credits on %d listing(s).' % ('at least ' if unknown else '', f(spent), counted),
          '- Other sellers: %d%s. In build: %d%s.' % (len(sellers), names(sellers), len(inbuild), names(inbuild))]
    need = num(d.get('sellers_needed'))
    if need is None:
        L.append('- Rule number: not given, none assumed.')
    else:
        L.append('- Rule number you gave: %s other seller(s). Bought from %d, in build %d. '
                 'A count of labels, not a rule verdict.' % (f(need), len(sellers), len(inbuild)))
    L += ['', '## Sold', '']
    earned = buyers = 0
    sold = rows(d, 'sold', warn)
    if sold:
        L += ['| Listing | Price | Buyers | Earned |', '|---|---|---|---|']
    for r in sold:
        name, price, n = str(r['name']).strip(), num(r.get('price')), num(r.get('buyers'))
        e = None if price is None or n is None else price * n
        if e is None:
            warn.append('%s needs a price and a buyer count; not in earned.' % name)
        else:
            earned += e
            buyers += n
        L.append('| %s | %s | %s | %s |' % tuple(
            [esc(name)] + ['?' if x is None else f(x) for x in (price, n, e)]))
    if not sold:
        L.append('Nothing recorded yet.')
    L += ['', '- Earned: %s credits from %s buyer(s), assuming each paid the listed price.'
          % (f(earned), f(buyers)), '', '## Wallet', '']
    start = num(d.get('start_credits'))
    if start is None:
        L.append('- Start credits not given. Net so far: %s (earned %s minus spent %s).'
                 % (f(earned - spent), f(earned), f(spent)))
    else:
        L.append('- Estimate: %s left (start %s + earned %s - spent %s). The marketplace balance is the real number.'
                 % (f(start + earned - spent), f(start), f(earned), f(spent)))
    if unknown:
        L.append('- Spend is a minimum: %d price(s) unknown.' % unknown)
    L += ['', '## Check', ''] + (['- ' + esc(w) for w in warn] or ['- Nothing flagged.'])
    return NL.join(L) + NL, warn


def selftest():
    d = {'me': 'my_label', 'start_credits': 100, 'sellers_needed': None,
         'bought': [
             {'name': 'Roamie', 'seller': 'sharanya36', 'paid': 3, 'status': 'in build'},
             {'name': 'Scout', 'seller': 'agi_developr', 'paid': 50, 'status': 'tried'},
             {'name': 'Tailor', 'seller': 'AGI_developr', 'paid': '20'},
             {'name': 'roamie', 'seller': 'Sharanya36', 'paid': 3},
             {'name': 'Mine', 'seller': 'My_Label', 'paid': 5},
             {'name': 'A|B', 'seller': '', 'paid': None},
             'junk'],
         'sold': [{'name': '__x__', 'price': 5, 'buyers': 2},
                  {'name': 'Free', 'price': 0, 'buyers': 4}, 7]}
    t, w = build(d)
    t2, _ = build({'me': 'x', 'sellers_needed': 3, 'bought': 'oops'})
    t3, _ = build([])
    checks = [
        'Spent: at least 73 credits on 4 listing(s).' in t,
        'Other sellers: 2 (agi_developr, sharanya36). In build: 1 (sharanya36).' in t,
        'Rule number: not given, none assumed.' in t,
        'Earned: 10 credits from 6 buyer(s)' in t,
        'Estimate: 37 left (start 100 + earned 10 - spent 73)' in t,
        '| A' + BS + '|B | - | ? | not stated | - |' in t,
        (BS + '_') * 2 + 'x' + (BS + '_') * 2 in t,
        len(w) == 6,
        '| Mine | My_Label (you) | 5 | not stated | - |' in t,
        'Rule number you gave: 3 other seller(s). Bought from 0, in build 0.' in t2
        and 'Net so far: 0 (earned 0 minus spent 0)' in t2,
        'File is not a JSON object' in t3,
    ]
    print('selftest: %d/%d' % (sum(checks), len(checks)))
    return 0 if all(checks) else 1


def main(a):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    if '--selftest' in a:
        return selftest()
    force, out = '--force' in a, None
    if '--write' in a:
        i = a.index('--write')
        if i + 1 >= len(a) or a[i + 1].startswith('--'):
            print('--write needs a file name')
            return 2
        out, a = a[i + 1], a[:i] + a[i + 2:]
    files = [x for x in a if not x.startswith('--')]
    if len(files) != 1:
        print('usage: ledger.py ledger.json [--write LEDGER.md] [--force] | --selftest')
        return 2
    try:
        with open(files[0], encoding='utf-8-sig') as fh:
            text, warn = build(json.load(fh))
    except (OSError, ValueError) as e:
        print('Cannot read %s: %s' % (files[0], e))
        return 2
    if not out:
        sys.stdout.write(text)
        return 0
    try:
        if os.path.exists(out) and not force:
            with open(out, encoding='utf-8-sig') as fh:
                if fh.readline().strip() != MARK:
                    print('%s exists and was not made by this script. Use another name or add --force.' % out)
                    return 2
        with open(out, 'w', encoding='utf-8') as fh:
            fh.write(text)
    except (OSError, ValueError) as e:
        print('Cannot write %s: %s' % (out, e))
        return 2
    print('Wrote %s with %d flag(s). Totals and flags:' % (out, len(warn)))
    print(NL.join(x for x in text.splitlines() if x.startswith('- ')))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
