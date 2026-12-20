#!/usr/bin/env python3
'''Snow Medal: a printable team certificate with facts counted from git log.
Standard library only, no network, one read-only git call. Author: AVemmos'''
import argparse, hashlib, html, math, os, subprocess, sys
from datetime import datetime

MARK = '<!-- snow-medal -->'
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
HONOURS = [  # (object, made-up honour): objects only, never people
    ('the terminal', 'Order of the Patient Terminal'),
    ('the space bar', 'Golden Mitten of Tireless Service'),
    ('the charging cable', 'Star of the Long Reach'),
    ('the coffee mug', 'Medal of Warm Refills'),
    ('the rubber duck', 'Cross of Quiet Listening'),
    ('the wifi router', 'Ribbon of Blinking Bravely'),
    ('the undo key', 'Order of Second Chances'),
    ('the sticky note', 'Laurel of Holding On'),
    ('the laptop fan', 'Snow Cross for Keeping Cool'),
    ('the tab key', 'Badge of Tidy Alignment'),
    ('the desk lamp', 'Lantern of the Late Hour'),
    ('the spare chair', 'Order of Standing By'),
]
CSS = '''@page{size:landscape;margin:10mm}
body{margin:0;background:#eef3f8;font-family:Georgia,serif;color:#1c2b3a}
.cert{box-sizing:border-box;width:255mm;height:180mm;margin:8mm auto;padding:12mm 18mm;background:#fff;border:3px double #3b6ea5;text-align:center;page-break-inside:avoid}
h1{font-size:30pt;letter-spacing:3px;margin:0 0 2mm}
.sub{font-size:12pt;color:#55708c}
.team{font-size:30pt;margin:5mm 0 1mm}
.proj{font-size:17pt;font-style:italic}
.facts{font-size:15pt;margin:5mm 0}
.hon{font-size:12pt;margin-top:3mm}
.fine{font-size:8.5pt;color:#6b7f93;margin-top:4mm}
@media print{body{background:#fff}.cert{margin:0}}'''
PAGE = '''<!doctype html>
%(mark)s
<html lang="en"><head><meta charset="utf-8"><title>Snow Medal: %(team)s</title><style>''' + CSS + '''</style></head><body><div class="cert">
<h1>SNOW MEDAL</h1><div class="sub">a keepsake certificate, presented with warmth to</div>
<div class="team">%(team)s</div><div class="proj">for %(project)s</div>
<div class="facts">who %(facts)s.</div>
%(seal)s
<div class="hon">With honours for %(obj)s: the <b>%(honour)s</b>.</div>
<div class="fine">Commit count and times come from the git log, as each commit recorded them. The honour is made up; the seal grows from the two names (fingerprint %(fp)s). No rank, no prize, no claim about results.</div>
</div></body></html>
'''


def read_dates(text):
    # ISO dates, one per line -> (sorted datetimes, count of unreadable lines)
    good, bad = [], 0
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            good.append(datetime.fromisoformat(line.replace('Z', '+00:00')))
        except ValueError:
            bad += 1
    good.sort(key=lambda d: d.timestamp())
    return good, bad


def fmt(d):
    return '%d %s %d, %02d:%02d' % (d.day, MONTHS[d.month - 1], d.year, d.hour, d.minute)


def facts(dates):
    if len(dates) == 1:
        return 'shipped 1 commit on %s' % fmt(dates[0])
    return 'shipped %d commits between %s and %s' % (len(dates), fmt(dates[0]), fmt(dates[-1]))


def seed(team, project):
    return hashlib.sha256(('%s|%s' % (team.strip().lower(), project.strip().lower())).encode('utf-8')).digest()


def honour(h):
    return HONOURS[h[14] % len(HONOURS)]


def seal(h):
    # six-fold snowflake from hash bytes: same names, same seal
    hue = 195 + h[0] % 30
    n = 2 + h[1] % 3
    parts = ['<line x1="0" y1="0" x2="0" y2="-88"/>']
    for i in range(n):
        pos = 22 + (60 // n) * i + h[2 + i] % 8
        ln = 8 + h[6 + i] % 14
        ang = math.radians(35 + h[10 + i] % 30)
        dx, dy = ln * math.sin(ang), ln * math.cos(ang)
        for s in (-1, 1):
            parts.append('<line x1="0" y1="-%d" x2="%.1f" y2="-%.1f"/>' % (pos, s * dx, pos + dy))
    arms = ''.join('<g transform="rotate(%d)">%s</g>' % (60 * k, ''.join(parts)) for k in range(6))
    return ('<svg viewBox="-110 -110 220 220" width="150" height="150" role="img" aria-label="snowflake seal">'
            '<circle r="104" fill="none" stroke="hsl(%d,55%%,45%%)" stroke-width="2" stroke-dasharray="3 5"/>'
            '<g stroke="hsl(%d,55%%,40%%)" stroke-width="4" stroke-linecap="round">%s</g></svg>' % (hue, hue, arms))


def build(team, project, dates):
    h = seed(team, project)
    obj, name = honour(h)
    e = html.escape
    return PAGE % {'mark': MARK, 'team': e(team), 'project': e(project), 'facts': e(facts(dates)),
                   'seal': seal(h), 'obj': obj, 'honour': name, 'fp': h.hex()[:8]}


def git_dates(repo):
    # the only git call: read-only, author dates only (no names, emails, messages, hashes)
    try:
        r = subprocess.run(['git', '-C', repo, 'log', '--format=%aI'], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as err:
        return None, str(err)
    if r.returncode != 0:
        return None, r.stderr.strip() or 'git log failed'
    return r.stdout, ''


def selftest():
    d, bad = read_dates('''2025-12-18T14:02:11+01:00

not a date
2025-12-17T09:30:00-08:00
2025-12-19T23:59:00+00:00''')
    one = read_dates('2025-12-18T14:02:11+01:00')[0]
    h1, h2 = seed('Team A', 'Sled'), seed(' team a ', 'SLED')
    page = build('<b>Team</b>', 'Sled & Co', d)
    checks = [
        len(d) == 3 and bad == 1,
        fmt(d[0]) == '17 Dec 2025, 09:30',
        fmt(d[-1]) == '19 Dec 2025, 23:59',
        facts(d) == 'shipped 3 commits between 17 Dec 2025, 09:30 and 19 Dec 2025, 23:59',
        facts(one) == 'shipped 1 commit on 18 Dec 2025, 14:02',
        h1 == h2 and seal(h1) == seal(h2),
        seal(h1) != seal(seed('Team B', 'Sled')),
        '<b>Team' not in page and '&lt;b&gt;Team' in page and 'Sled &amp; Co' in page,
        page.count('<svg') == 1 and MARK in page[:300],
        read_dates('') == ([], 0),
    ]
    ok = sum(1 for c in checks if c)
    print('selftest: %d/%d' % (ok, len(checks)))
    return 0 if ok == len(checks) else 1


def main(argv=None):
    p = argparse.ArgumentParser(description='Snow Medal: certificate with facts from your git log')
    p.add_argument('--team')
    p.add_argument('--project')
    p.add_argument('--repo', default='.')
    p.add_argument('--log', help='file holding the output of: git log --format=%%aI')
    p.add_argument('--out', default='certificate.html')
    p.add_argument('--force', action='store_true')
    p.add_argument('--selftest', action='store_true')
    a = p.parse_args(argv)
    if a.selftest:
        return selftest()
    if not a.team or not a.project:
        p.error('--team and --project are required')
    if a.log:
        with open(a.log, encoding='utf-8') as f:
            text = f.read()
        src = 'pasted log (%s)' % a.log
    else:
        text, err = git_dates(a.repo)
        src = 'git log'
        if text is None:
            print('No commits read: %s' % err)
            print('Nothing is invented. Run inside a git repo, or save the output of')
            print('git log --format=%aI to a file and pass --log FILE.')
            return 2
    dates, bad = read_dates(text)
    if not dates:
        print('0 commits found in %s, so there is nothing to certify yet.' % src)
        return 2
    if os.path.exists(a.out) and not a.force:
        with open(a.out, encoding='utf-8', errors='replace') as f:
            if MARK not in f.read(300):
                print('%s exists and was not made by Snow Medal. Use --out or --force.' % a.out)
                return 2
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write(build(a.team, a.project, dates))
    h = seed(a.team, a.project)
    obj, name = honour(h)
    skipped = ' | skipped %d unreadable lines' % bad if bad else ''
    print('MEDAL: %s, %s | %s | source: %s%s' % (a.team, a.project, facts(dates), src, skipped))
    print('HONOUR: %s, %s | seal fingerprint %s | wrote %s' % (obj, name, h.hex()[:8], a.out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
