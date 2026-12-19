#!/usr/bin/env python3
# Gingerbread Repo: draw a folder's top level as an ASCII gingerbread house.
# Read-only: lists names and counts files. Never opens a file, writes nothing,
# uses no network. Standard library only, Python 3.6+. Author: AVemmos
import argparse
import os
import sys

W = 32
CAP = 5000
Q = chr(39)
FENCE = chr(96) * 3
SKIP = {'node_modules', 'vendor', 'venv', 'env', 'virtualenv', '__pycache__',
        'dist', 'build', 'target', 'out', 'coverage', 'bower_components',
        'site-packages'}
TESTS = {'test', 'tests', '__tests__', 'spec', 'specs', 'e2e'}


def clean(s):
    s = ''.join(c if c.isprintable() else '?' for c in str(s))
    return s.replace(chr(96), Q)


def fit(s, n):
    s = clean(s)
    return s if len(s) <= n else s[:n - 2] + '..'


def files_word(n):
    if n >= CAP:
        return str(CAP) + '+ files'
    return str(n) + (' file' if n == 1 else ' files')


def is_test_file(f):
    f = f.lower()
    return f.startswith('test_') or '_test.' in f or '.test.' in f or '.spec.' in f


def count_files(path):
    n = 0
    for _root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if not d.startswith('.') and d.lower() not in SKIP]
        n += sum(1 for f in files if not f.startswith('.'))
        if n >= CAP:
            return CAP
    return n


def scan(path):
    dirs, files = [], []
    with os.scandir(path) as it:
        for e in it:
            if e.name.startswith('.'):
                continue
            if e.is_dir(follow_symlinks=False):
                if e.name.lower() not in SKIP:
                    dirs.append((e.name, count_files(e.path)))
            else:
                files.append(e.name)
    return dirs, files


def build(name, dirs, files, roof=None):
    dirs = sorted(dirs, key=lambda d: (-d[1], d[0].lower()))
    files = sorted(files, key=str.lower)
    tests = [d for d in dirs if d[0].lower() in TESTS]
    top, chosen = None, False
    if roof:
        want = roof.strip('/' + chr(92)).lower()
        for d in dirs:
            if d[0].lower() == want:
                top, chosen = d, True
                break
    if top is None:
        top = next((d for d in dirs if d not in tests), None)
    found = next((d for d in tests if d is not top), None)
    others = [d for d in dirs if d is not top and d is not found]
    readme = next((f for f in files if f.lower().startswith('readme')), None)
    tfiles = [f for f in files if is_test_file(f)]

    if top:
        r_name, r_sub = fit(top[0] + '/', 18), files_word(top[1])
    elif files:
        r_name, r_sub = 'loose files', files_word(len(files))
    else:
        r_name, r_sub = 'fresh snow', 'room to build'
    fills = ['', '', 'o  o', '', 'o  o  o  o', r_name, r_sub,
             'o  o  o  o  o  o  o  o']
    L = ['()'.center(W)]
    for i, text in enumerate(fills):
        pad = ' ' * (2 * (7 - i))
        L.append(pad + '.' + Q + text.center(4 * i) + Q + '.' + pad)
    L.append(Q + '~' * (W - 2) + Q)

    side = '|' if readme else ':'
    sign = fit(readme, 10) if readme else 'welcome!'
    knob = '      o ' if readme else ' ' * 8
    win = ['.--.', '|++|', Q + '--' + Q, '    ', 'o  o']
    door = [sign.center(10), '.--------.', side + ' ' * 8 + side,
            side + knob + side, side + ' ' * 8 + side]
    for a, d in zip(win, door):
        L.append('  |  ' + a + '  ' + d + '  ' + a + '  |  ')
    L.append('  +' + '-' * 26 + '+  ')

    if found:
        base = ' ' + fit(found[0] + '/', 14) + ' ' + files_word(found[1]) + ' '
    elif tfiles:
        base = ' ' + str(len(tfiles)) + ' test file' + ('' if len(tfiles) == 1 else 's') + ' '
    else:
        base = ''
    if base:
        L.append('[' + base.center(W - 2, '#') + ']')
    else:
        L += ['   ()' + '      ()' * 3 + '   '] * 2
    L.append((' ' + fit(name or 'my project', 24) + ' ').center(W, '='))

    G = []
    if top:
        why = 'picked by you' if chosen else 'your biggest folder, keeping the snow off'
        G.append('Roof: ' + fit(top[0], 40) + '/ (' + files_word(top[1]) + '), ' + why + '.')
    elif files:
        G.append('Roof: thatched with your ' + files_word(len(files)) + ' at the top level.')
    else:
        G.append('Roof: fresh snow, with room to build.')
    if roof and not chosen:
        G.append('Note: no top-level folder called ' + fit(roof, 40) + ', so the roof was chosen for you.')
    if readme:
        G.append('Front door: ' + fit(readme, 40) + ', where every guest comes in.')
    else:
        G.append('Front door: no README yet, so the doorway stands open. Guests welcome.')
    if found:
        G.append('Foundation: ' + fit(found[0], 40) + '/ (' + files_word(found[1]) + '), baked firm.')
    elif tfiles:
        G.append('Foundation:' + base + 'at the top level, baked firm.')
    else:
        G.append('Foundation: no top-level tests, so it stands on marshmallow stilts. Squishy, but hopeful.')
    if others:
        names = [fit(d[0], 20) + '/' for d in others[:6]]
        more = len(others) - len(names)
        G.append('Gumdrops: ' + ', '.join(names) + (' and ' + str(more) + ' more' if more else '') + '.')
    loose = len(files) - (1 if readme else 0)
    if top and loose > 0:
        G.append('Sprinkles: ' + files_word(loose).replace('file', 'loose file') + ' at the top level.')
    return L, G


def render(house, legend, markdown=False):
    out = [x.rstrip() for x in house]
    if markdown:
        out = [FENCE + 'text'] + out + [FENCE]
        legend = ['- ' + g for g in legend]
    return out + ([''] + legend if legend else [])


def selftest():
    d0 = [('src', 40), ('tests', 90), ('docs', 3)]
    f0 = ['README.md', 'LICENSE', 'setup.py']
    wide = lambda h: all(len(x) == W for x in h)
    lng = 'a-very-long-folder-name-that-goes-on-and-on'
    h, g = build('Snow Day Planner', d0, f0)
    h2, g2 = build('x', [('app', 5)], ['main.py'])
    h3, g3 = build('', [], [])
    h4, g4 = build(lng * 2, [(lng, CAP), ('tests', CAP)], ['README-' + lng + '.md'])
    h5, g5 = build('x', d0, f0, 'docs')
    h6, g6 = build('x', [('app', 2)], ['test_app.py'])
    tick = build('x', [('a' + chr(96) + 'b', 1)], [])[0]
    md = render(h, g, True)
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        ok_scan = os.path.basename(__file__) in scan(here)[1]
    except OSError:
        ok_scan = False
    checks = [
        ('every line is 32 columns wide', wide(h)),
        ('biggest non-test folder is the roof', 'src/' in h[6] and '40 files' in h[7]),
        ('tests folder is the foundation, not the roof',
         'tests/' in h[-2] and '#' in h[-2] and 'tests' not in h[6]),
        ('README is the front door', 'README.md' in h[10]),
        ('no tests gives marshmallow stilts',
         h2[-2].count('()') == 4 and any('marshmallow' in s for s in g2)),
        ('no README gives an open doorway', 'welcome!' in h2[10] and wide(h2)),
        ('an empty folder still bakes', wide(h3) and 'fresh snow' in h3[6]),
        ('long names are shortened, not rejected', wide(h4) and '..' in h4[6]),
        ('--roof picks the folder you name', 'docs/' in h5[6]),
        ('top-level test files count as a foundation', '1 test file ' in h6[-2]),
        ('--markdown fences the house; names cannot break it',
         md[0].startswith(FENCE) and md[len(h) + 1] == FENCE
         and chr(96) not in chr(10).join(tick)),
        ('read-only scan of this folder finds this script', ok_scan),
    ]
    passed = 0
    for label, ok in checks:
        passed += 1 if ok else 0
        print(('ok   ' if ok else 'FAIL ') + label)
    print(str(passed) + '/' + str(len(checks)) + ' checks passed')
    return 0 if passed == len(checks) else 1


def main(argv=None):
    p = argparse.ArgumentParser(description='Draw a folder as an ASCII gingerbread house (read-only).')
    p.add_argument('path', nargs='?', default='.', help='project folder (default: current)')
    p.add_argument('--name', help='label for the baking tray (default: folder name)')
    p.add_argument('--roof', help='top-level folder to use as the roof')
    p.add_argument('--markdown', action='store_true', help='wrap the house in a code fence')
    p.add_argument('--no-legend', action='store_true', help='print the house only')
    p.add_argument('--selftest', action='store_true', help='run the offline checks')
    a = p.parse_args(argv)
    try:
        sys.stdout.reconfigure(errors='replace')
    except Exception:
        pass
    if a.selftest:
        return selftest()
    try:
        dirs, files = scan(a.path)
    except OSError as e:
        print('Could not read ' + clean(a.path) + ': ' + clean(e.strerror or e), file=sys.stderr)
        return 2
    name = a.name or os.path.basename(os.path.abspath(a.path))
    house, legend = build(name, dirs, files, a.roof)
    print(chr(10).join(render(house, [] if a.no_legend else legend, a.markdown)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
