#!/usr/bin/env python3
# Lost Mittens: a printable lost-and-found poster for a feature you cut.
# Standard library only, no network. Author: AVemmos
import argparse, hashlib, html, os, re, subprocess, sys
from datetime import datetime

MARK = '<!-- lost-mittens -->'
TRAITS = [
    'Small, well loved and very nearly finished.',
    "Answers to 'v2'. Comes when called, eventually.",
    'Shy around deadlines. Friendly once merged.',
    'Was doing its best. So were we.',
    'Looks wonderful in the mock-up.',
    "Last heard saying 'right after the demo, I promise'.",
]
COLOURS = ['#c0392b', '#1f7a5c', '#2c5f9e', '#8e44ad', '#d2691e']
STOCK_SEEN = 'in the planning doc, looking hopeful'
STOCK = 'Last seen is a stock line, not a fact.'
MITTEN = """<svg viewBox='0 0 120 140' width='150' height='175' role='img' aria-label='one lost mitten'>
<path d='M60 122 q-22 20 -48 6' fill='none' stroke='#888' stroke-width='2' stroke-dasharray='4 4'/>
<ellipse cx='97' cy='72' rx='11' ry='20' transform='rotate(25 97 72)' fill='%s'/>
<path d='M30 100 V58 Q30 14 60 14 Q90 14 90 58 V100 Z' fill='%s'/>
<rect x='25' y='98' width='70' height='24' rx='7' fill='#f4efe6' stroke='%s' stroke-width='3'/>
<path d='M60 40 v26 M47 53 h26 M51 44 l18 18 M69 44 l-18 18' stroke='#fff' stroke-width='3' stroke-linecap='round'/>
</svg>"""
PAGE = """<!doctype html>
<html lang='en'><!-- lost-mittens --><head><meta charset='utf-8'><title>LOST: @@FEATURE@@</title>
<style>
@page{size:A4 portrait;margin:12mm}
body{font-family:Georgia,serif;text-align:center;color:#222;margin:0 auto;max-width:180mm}
h1{font:900 96px/1 Impact,sans-serif;letter-spacing:8px;margin:10px 0 0}
h2{font-size:38px;margin:6px 0}
p{font-size:21px;margin:8px 0}
.big{font-size:26px}
.note{font-size:12px;color:#666;margin-top:14px}
.tabs{display:flex;border-top:2px dashed #555;margin-top:18px}
.tabs div{flex:1;border-right:2px dashed #555;padding:8px 0;height:50mm;overflow:hidden;writing-mode:vertical-rl;font:13px Arial,sans-serif}
.tabs div:last-child{border-right:0}
</style></head><body>
<h1>LOST</h1>
@@MITTEN@@
<h2>one @@FEATURE@@</h2>
<p><i>@@TRAIT@@</i></p>
<p class='big'><b>Last seen:</b> @@SEEN@@</p>
<p class='big'><b>Reward:</b> @@REWARD@@</p>
<p>If found, please return to @@HOME@@. No questions asked.</p>
<p class='note'>@@NOTE@@ Nobody lost it: it was cut on purpose, and that was a fair call.</p>
<div class='tabs'>@@TABS@@</div>
</body></html>
"""


def pick(items, key):
    n = int(hashlib.sha256(key.lower().encode('utf-8')).hexdigest(), 16)
    return items[n % len(items)]


def compact(s):
    return re.sub(r'[^a-z0-9]+', '', s.lower())


def clean(s):
    return re.sub(r'^(one|a|an|the)\s+', '', ' '.join(s.split()), flags=re.I)


def scrub(s):
    s = re.sub(r'\S+@\S+|https?://\S+|@\w+', '[hidden]', s)
    return re.sub(r'\b(?=[0-9a-f]*\d)[0-9a-f]{7,40}\b', '[hidden]', s)


def guard(*texts):
    for t in texts:
        if t and re.search(r'@\w|\w@', t):
            raise ValueError('no @names or emails: the joke is about the feature, never a person')


def refused(*texts):
    try:
        guard(*texts)
    except ValueError:
        return True
    return False


def when(iso):
    try:
        return datetime.fromisoformat(iso.strip()).strftime('%A, %d %b %Y, %H:%M')
    except ValueError:
        return iso.strip()


def find_seen(lines, feature):
    # lines: ISO date, a tab, the subject; newest first. Returns text or None.
    key = compact(feature)
    for line in lines:
        date, _, subject = line.partition('\t')
        if key and key in compact(subject):
            return "%s, in a commit titled '%s'" % (when(date), scrub(subject.strip())[:80])
    return None


def resolve(feature, typed, lines, asked):
    # Returns (last seen, small-print note). Never invents a commit.
    if typed:
        return typed, 'Last seen is as typed.'
    if not asked:
        return STOCK_SEEN, STOCK
    if lines is None:
        return STOCK_SEEN, 'No git data here. ' + STOCK
    if len(compact(feature)) < 3:
        return STOCK_SEEN, 'Name too short to search the log. ' + STOCK
    found = find_seen(lines, feature)
    if found:
        return found, 'Last seen is the newest commit subject that mentions it (a text match).'
    return STOCK_SEEN, 'No commit subject in the newest 500 mentions it. ' + STOCK


def git_lines():
    try:
        r = subprocess.run(['git', 'log', '-n', '500', '--format=%aI%x09%s'],
                           capture_output=True, encoding='utf-8', errors='replace')
    except OSError:
        return None
    return r.stdout.splitlines() if r.returncode == 0 else None


def build(feature, seen, reward, home, note, tabs=8):
    e = html.escape
    colour = pick(COLOURS, feature)
    tab = '<div>%s &middot; seen it?</div>' % e(feature)
    parts = (('MITTEN', MITTEN % (colour, colour, colour)), ('FEATURE', e(feature)),
             ('TRAIT', e(pick(TRAITS, feature + '!'))), ('SEEN', e(seen)),
             ('REWARD', e(reward)), ('HOME', e(home)), ('NOTE', e(note)), ('TABS', tab * tabs))
    out = PAGE
    for key, value in parts:
        out = out.replace('@@' + key + '@@', value)
    return out


def selftest():
    log = ['2025-12-19T15:02:00+00:00\tfix typo in README',
           '2025-12-18T14:05:00+00:00\tadd Dark-Mode toggle, ask sam@example.com',
           '2025-12-17T09:00:00+00:00\tdark mode spike']
    hit = find_seen(log, 'dark mode') or ''
    page = build('dark <mode>', 'Friday, 3 pm', 'one cookie', 'v2', 'note')
    checks = [
        ('compact ignores case and dashes', compact('Dark-Mode') == 'darkmode'),
        ('newest matching subject wins', '18 Dec 2025, 14:05' in hit),
        ('weekday is spelled out', hit.startswith('Thursday')),
        ('email in a subject is hidden', 'sam@' not in hit and '[hidden]' in hit),
        ('no match returns None', find_seen(log, 'offline sync') is None),
        ('no match is said in the note', 'No commit subject' in resolve('offline sync', None, log, True)[1]),
        ('typed last seen wins over git', resolve('dark mode', 'Friday', log, True)[0] == 'Friday'),
        ('missing git data is said', 'No git data' in resolve('dark mode', None, None, True)[1]),
        ('short names are not searched', 'too short' in resolve('ai', None, log, True)[1]),
        ('html is escaped', 'dark &lt;mode&gt;' in page and '<mode>' not in page),
        ('eight tear-off tabs', page.count('seen it?') == 8),
        ('no placeholder left', '@@' not in page),
        ('same name, same mitten', pick(COLOURS, 'Dark Mode') == pick(COLOURS, 'dark mode')),
        ('@names are refused', refused('ask @sam')),
        ('leading one is trimmed', clean('One dark mode ') == 'dark mode'),
    ]
    bad = [name for name, ok in checks if not ok]
    for name in bad:
        print('FAIL:', name)
    print('selftest: %d/%d' % (len(checks) - len(bad), len(checks)))
    return 1 if bad else 0


def main(argv=None):
    p = argparse.ArgumentParser(description='Lost-and-found poster for a feature you cut.')
    p.add_argument('feature', nargs='?', help='the feature you cut, for example: dark mode')
    p.add_argument('--last-seen', help='where and when you last saw it')
    p.add_argument('--reward', default='one cookie')
    p.add_argument('--home', default='the next version', help='where to return it')
    p.add_argument('--git', action='store_true',
                   help='fill last seen from the newest commit subject that mentions it')
    p.add_argument('--out', default='poster.html')
    p.add_argument('--force', action='store_true', help='overwrite a file this script did not make')
    p.add_argument('--selftest', action='store_true')
    a = p.parse_args(argv)
    if a.selftest:
        return selftest()
    if not a.feature or not a.feature.strip():
        p.error('name the feature you cut, for example: dark mode')
    feature = clean(a.feature)
    try:
        guard(feature, a.last_seen, a.reward, a.home)
    except ValueError as err:
        print('REFUSED:', err)
        return 2
    if os.path.exists(a.out) and not a.force:
        with open(a.out, encoding='utf-8', errors='replace') as f:
            if MARK not in f.read(400):
                print('REFUSED: %s exists and is not a Lost Mittens poster; use --out or --force' % a.out)
                return 2
    lines = git_lines() if a.git and not a.last_seen else None
    seen, note = resolve(feature, a.last_seen, lines, a.git)
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write(build(feature, seen, a.reward, a.home, note))
    print('POSTER: %s | LOST: one %s | last seen: %s | source: %s' % (a.out, feature, seen, note))
    return 0


if __name__ == '__main__':
    sys.exit(main())
