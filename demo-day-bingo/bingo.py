#!/usr/bin/env python3
# Demo Day Bingo: one self-contained HTML bingo card, seeded by a team name.
# Standard library only, no network. Writes only the --out file. Author: AVemmos.
import argparse, hashlib, html, os, sys

MARK = '<!-- demo-day-bingo -->'
FREE = 'You shipped'
RULES = ('Mark a square when it happens in any demo. Five in a row: clap for whoever is '
         'on stage when they finish. Squares are moments, never people.')
POOL = '''A live demo works first time
The wifi gets a thank-you
An agent replies in under 2 seconds
The word 'agentic'
A snowflake on a slide
Applause before the end
Two agents talk to each other
A QR code on screen
A thank-you slide
The room laughs together
A hot drink on the podium
JSON on the big screen
The word 'pipeline'
A cheer from the back row
A prompt typed live
A mascot appears
The phrase 'multi-agent'
The snacks get a mention
A demo runs from a phone
A README on the projector
A chart with a line going up
An emoji in a terminal
A question gets a big smile
Somebody says 'ship it'
Dark mode on the projector
A high five on stage
A festive hat
The phrase 'under the hood'
A project name with a pun
A timer on screen
An agent tells a joke
A map on screen
The word 'vibes'
A fix made live gets applause
A demo finishes under time
The font gets bigger for the room
A backup recording saves the day
Someone says 'one more thing'
A winter pun lands
An agent says thank you
The phrase 'end to end'
A spinner gets a cheer'''.splitlines()
CSS = '''body{font-family:system-ui,sans-serif;margin:0;background:#eef5fb;color:#12263a}
section{max-width:640px;margin:24px auto;padding:0 12px;text-align:center}
h1{margin:0;font-size:28px}
.t{margin:4px 0 12px;font-size:14px}
.g{display:grid;grid-template-columns:repeat(5,1fr);gap:6px}
.c{aspect-ratio:1;min-width:0;border:2px solid #12263a;border-radius:8px;background:#fff;color:inherit;font:inherit;font-size:13px;padding:4px;cursor:pointer;overflow-wrap:anywhere}
.c.on{background:#bfe0f5;text-decoration:line-through}
.c.free{background:#12263a;color:#fff;font-weight:bold;text-decoration:none;cursor:default}
.win{font-size:20px;font-weight:bold}
.r{font-size:12px}
@media print{body{background:#fff}section{margin:0 auto;page-break-after:always}section:last-of-type{page-break-after:auto}.c,.c.on,.c.free{background:#fff;color:#000;text-decoration:none}.c.free{border-width:5px}.win{display:none}}'''
JS = '''document.querySelectorAll('section').forEach(function(s){
var c=s.querySelectorAll('.c'),w=s.querySelector('.win');
function on(i){return c[i].classList.contains('on')}
function check(){var L=[],i,j,r,k;
for(i=0;i<5;i++){r=[];k=[];for(j=0;j<5;j++){r.push(i*5+j);k.push(j*5+i)}L.push(r,k)}
L.push([0,6,12,18,24],[4,8,12,16,20]);
w.hidden=!L.some(function(l){return l.every(on)})}
c.forEach(function(b,i){b.addEventListener('click',function(){if(i!==12){b.classList.toggle('on');check()}})})
});'''


def digest(*parts):
    return hashlib.sha256('|'.join(parts).encode('utf-8')).hexdigest()


def card(name, n=1, extras=()):
    # Returns (25 cells, 8-char fingerprint). Sorting by hash keeps it stable on any Python 3.
    seed = ' '.join(name.split()).casefold() + '#' + str(n)
    ex, seen = [], {FREE.casefold()}
    for e in extras:
        e = ' '.join(e.split())
        if e and e.casefold() not in seen and len(ex) < 6:
            ex.append(e)
            seen.add(e.casefold())
    rest = sorted((s for s in POOL if s.casefold() not in seen), key=lambda s: digest(seed, s))
    cells = sorted(ex + rest[:24 - len(ex)], key=lambda s: digest(seed, 'pos', s))
    cells.insert(12, FREE)
    return cells, digest(seed, *cells)[:8]


def page(name, count=1, extras=()):
    safe = html.escape(name)
    out = ['<!doctype html>' + MARK + '<html lang="en"><head><meta charset="utf-8">' +
           '<meta name="viewport" content="width=device-width,initial-scale=1"><title>Demo Day Bingo: ' +
           safe + '</title><style>' + CSS + '</style></head><body>']
    for n in range(1, count + 1):
        cells, fp = card(name, n, extras)
        grid = ''.join('<button class="c%s">%s</button>' % (' free on' if i == 12 else '', html.escape(c))
                       for i, c in enumerate(cells))
        head = ' &middot; card %d of %d &middot; #%s</p>' % (n, count, fp)
        out.append('<section><h1>Demo Day Bingo</h1><p class="t">' + safe + head + '<div class="g">' + grid +
                   '</div><p class="win" hidden>Bingo! Clap for whoever is on stage.</p><p class="r">' +
                   RULES + '</p></section>')
    out.append('<script>' + JS + '</script></body></html>')
    return ''.join(out)


def selftest():
    name = 'Snow Day Planner'
    c1, f1 = card(name)
    ex = card('A', 1, ['Hot cocoa spotted', 'hot cocoa  spotted'] + ['x%d' % i for i in range(7)])[0]
    h = page('<b>x</b>', 2, ['<i>y</i>'])
    tests = [
        ('pool: 24+ unique squares, each 36 chars or fewer',
         len(POOL) >= 24 and len({s.casefold() for s in POOL}) == len(POOL) and max(map(len, POOL)) <= 36),
        ('25 cells with the free centre', len(c1) == 25 and c1[12] == FREE),
        ('no square repeats on a card', len(set(c1)) == 25),
        ('same name gives the same card', card('  snow day   PLANNER ') == (c1, f1)),
        ('another name gives another card', card('Frost Bot')[0] != c1),
        ('card 2 differs from card 1', card(name, 2)[0] != c1),
        ('extras appear, deduped, capped at 6',
         'Hot cocoa spotted' in ex and len(set(ex)) == 25 and sum(s[0] == 'x' for s in ex) == 5),
        ('name and extras are HTML-escaped', '<b>x' not in h and '<i>y' not in h and '&lt;b&gt;x' in h),
        ('marker, print rules and two cards in the page',
         h.startswith('<!doctype html>' + MARK) and '@media print' in h and h.count('<section>') == 2),
    ]
    ok = 0
    for label, passed in tests:
        ok += bool(passed)
        print(('PASS  ' if passed else 'FAIL  ') + label)
    print('%d/%d' % (ok, len(tests)))
    return 0 if ok == len(tests) else 1


def main(argv=None):
    p = argparse.ArgumentParser(description='Demo Day Bingo: a kind 5x5 card seeded by a team name.')
    p.add_argument('team', nargs='?', help='team or project name')
    p.add_argument('--name', help='same as the positional; write --name=-Dash for a name starting with a dash')
    p.add_argument('--cards', type=int, default=1, help='cards in the file, 1 to 30, one per printed page')
    p.add_argument('--extra', action='append', default=[], metavar='TEXT', help='your own square (3 to 36 chars, up to 6)')
    p.add_argument('--out', default='bingo.html')
    p.add_argument('--force', action='store_true', help='overwrite a file this script did not make')
    p.add_argument('--text', action='store_true', help='print the grid as text and write nothing')
    p.add_argument('--selftest', action='store_true')
    a = p.parse_args(argv)
    if a.selftest:
        return selftest()
    name = ' '.join((a.name or a.team or '').split())
    if not 1 <= len(name) <= 60:
        p.error('give a team or project name of 1 to 60 characters')
    if not 1 <= a.cards <= 30:
        p.error('--cards must be 1 to 30')
    if len(a.extra) > 6 or any(not 3 <= len(' '.join(e.split())) <= 36 for e in a.extra):
        p.error('--extra: up to 6 squares of 3 to 36 characters each')
    if a.text:
        for n in range(1, a.cards + 1):
            cells, fp = card(name, n, a.extra)
            print('Card %d of %d for %s  #%s' % (n, a.cards, name, fp))
            for r in range(0, 25, 5):
                print('  ' + ' | '.join(cells[r:r + 5]))
        return 0
    if os.path.exists(a.out) and not a.force:
        with open(a.out, encoding='utf-8', errors='replace') as f:
            if MARK not in f.read(200):
                print('Not overwriting %s: this script did not make it. Use --out or --force.' % a.out, file=sys.stderr)
                return 1
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write(page(name, a.cards, a.extra))
    prints = ' '.join('#' + card(name, n, a.extra)[1] for n in range(1, a.cards + 1))
    print('Wrote %s: %d card(s) for %s. Fingerprints: %s' % (a.out, a.cards, name, prints))
    return 0


if __name__ == '__main__':
    sys.exit(main())
