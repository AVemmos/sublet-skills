#!/usr/bin/env python3
# Cocoa Break: a terminal timer where an ASCII mug of cocoa fills up.
# Standard library only. No network, writes no files. Author: AVemmos
import argparse
import os
import random
import sys
import time

W, H = 16, 8
HANDLE = ['--.', '  |', '  |', "--'"]
STEAM = ['     (    )   (', '      )  (     )']
LINES = [
    'Stand up, dear. The bug will wait.',
    'Drink some water too. Cocoa does not count, I checked.',
    'Look out of a window for a minute. The code will still be there.',
    'Stretch your shoulders, love. You are sitting like a question mark.',
    'You did good work. Now go and find a snack.',
    'Save your file, then rest your eyes. In that order, dear.',
    'Nobody ever fixed a bug by glaring at it. Go for a little walk.',
    'I am proud of you. Mug down, feet up, five minutes.',
    'Your tests can run without you watching them, dear.',
    'Roll your wrists. They have typed a great deal today.',
    'Say hello to a teammate. They would like a break as well.',
    'Breathe in slowly, like the cocoa is too hot. There you go.',
    'The semicolon will turn up. They always do. Rest first.',
    'Put a jumper on if you are cold, and step away from the screen.',
    'That is enough for one mug. The rest can wait until you are back.',
    'Blink, dear. Properly. A few times.',
]


def clean(name):
    return ''.join(c for c in str(name) if c.isprintable()).strip()[:40]


def clock(seconds):
    s = int(seconds)
    return '%d:%02d' % (s // 60, s % 60)


def mallows(elapsed, total):
    n = int(elapsed // 300)
    return max(1, n) if elapsed >= total else n


def level(elapsed, total):
    return min(H, int(H * elapsed / total + 1e-9))


def surface(n, blank):
    shown = min(n, 5)
    if not shown:
        return blank * W
    return blank.join(['[]'] * shown).center(W, blank)


def frame(elapsed, total, line=None, name=''):
    total = float(total)
    elapsed = max(0.0, min(float(elapsed), total))
    done = elapsed >= total
    lv, n = level(elapsed, total), mallows(elapsed, total)
    top = H - lv
    rows = list(STEAM) if done else ['', '']
    rows.append('  .' + '-' * W + '.')
    for r in range(H):
        if lv and r == top:
            inner = surface(n, '~')
        elif lv and r > top:
            inner = '#' * W
        elif not lv and r == H - 1:
            inner = surface(n, ' ')
        else:
            inner = ' ' * W
        rows.append('  |' + inner + '|' + (HANDLE[r - 1] if 1 <= r <= 4 else ''))
    rows.append("  '" + '-' * W + "'")
    rows.append(' \\' + '_' * (W + 2) + '/')
    rows.append('')
    if name:
        rows.append('Cocoa break for: ' + name)
    rows.append('%s of %s | mug %d%% | marshmallows %d'
                % (clock(elapsed), clock(total), int(100 * elapsed / total), n))
    if done:
        rows += ['Grandma Cocoa says:', '  "%s"' % (line or LINES[0]),
                 '(one of her %d fixed lines, picked by a script)' % len(LINES)]
    else:
        rows += ['Still pouring. Keep going, dear.', '', '']
    return rows


def out(text):
    enc = sys.stdout.encoding or 'ascii'
    sys.stdout.write(text.encode(enc, 'replace').decode(enc, 'replace'))
    sys.stdout.flush()


def selftest():
    T = 1500
    e, h, f = frame(0, T), frame(750, T), frame(T, T, LINES[3])
    body = lambda fr: fr[3:3 + H]
    txt = '\n'.join
    big = txt(frame(3600, 3600))
    checks = [
        ('empty mug at start', not any('#' in r or '~' in r for r in body(e)) and e[0] == ''),
        ('half mug', sum('#' in r for r in body(h)) == 3 and sum('~' in r for r in body(h)) == 1),
        ('full mug with steam', sum('#' in r for r in body(f)) == 7 and f[0].strip() != ''),
        ('mug walls line up', all(r.startswith('  |') and r[3 + W] == '|'
                                  for fr in (e, h, f) for r in body(fr))),
        ('same frame height', len(e) == len(h) == len(f)),
        ('marshmallow every five minutes', [mallows(299, T), mallows(300, T), mallows(T, T)] == [0, 1, 5]),
        ('short timer gets one at the end', mallows(60, 120) == 0 and mallows(120, 120) == 1),
        ('two marshmallows drawn at 10 min', txt(frame(600, T)).count('[]') == 2),
        ('mug shows 5, count stays true', big.count('[]') == 5 and 'marshmallows 12' in big),
        ('early marshmallow waits at the bottom', '[]' in body(frame(300, 3600))[-1]),
        ('line only when done', 'Grandma Cocoa says' not in txt(h) and LINES[3] in txt(f)),
        ('lines ASCII, short, unique', len(set(LINES)) == len(LINES) and all(
            len(l) <= 72 and all(ord(c) < 128 for c in l) for l in LINES)),
        ('name cleaned', '\x1b' not in clean('a\x1b[31mb') and len(clean('x' * 99)) == 40),
        ('clock', clock(750) == '12:30' and clock(59.9) == '0:59'),
    ]
    ok = sum(1 for _, good in checks if good)
    for label, good in checks:
        if not good:
            out('FAIL: %s\n' % label)
    out('selftest: %d/%d\n' % (ok, len(checks)))
    return 0 if ok == len(checks) else 1


def main(argv=None):
    p = argparse.ArgumentParser(description='Cocoa Break: a mug of cocoa fills while you work.')
    p.add_argument('minutes', nargs='?', type=float, default=25.0, help='timer length, 0.1 to 240 (default 25)')
    p.add_argument('--name', default='', help='who or what the break is for')
    p.add_argument('--still', action='store_true', help='print one frame and exit')
    p.add_argument('--at', type=float, default=None, help='minutes elapsed for a still (default: finished)')
    p.add_argument('--markdown', action='store_true', help='a still wrapped in a code fence')
    p.add_argument('--seed', type=int, default=None, help='same seed, same line')
    p.add_argument('--quiet', action='store_true', help='no terminal bell at the end')
    p.add_argument('--selftest', action='store_true', help='check the drawing logic')
    a = p.parse_args(argv)
    if a.selftest:
        return selftest()
    if not 0.1 <= a.minutes <= 240:
        out('Grandma Cocoa sets timers from 0.1 to 240 minutes, dear.\n')
        return 2
    total = a.minutes * 60.0
    name = clean(a.name)
    line = random.Random(a.seed).choice(LINES)
    still = a.still or a.markdown
    if still or not sys.stdout.isatty():
        if not still:
            sys.stderr.write('(not a terminal: one still shown; run this in your own terminal for the timer)\n')
        at = total if a.at is None else max(0.0, min(a.at * 60.0, total))
        body = '\n'.join(l.rstrip() for l in frame(at, total, line, name)).strip('\n')
        out(('```text\n%s\n```\n' % body) if a.markdown else body + '\n')
        return 0
    if os.name == 'nt':
        os.system('')
    start = time.monotonic()
    out('\033[2J')
    try:
        while True:
            el = min(total, time.monotonic() - start)
            out('\033[H' + ''.join(l + '\033[K\n' for l in frame(el, total, line, name)))
            if el >= total:
                break
            time.sleep(min(1.0, total - el))
    except KeyboardInterrupt:
        out('\nStopped at %s. Half a mug still counts, dear.\n' % clock(time.monotonic() - start))
        return 0
    if not a.quiet:
        out('\a')
    return 0


if __name__ == '__main__':
    sys.exit(main())
