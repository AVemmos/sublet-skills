#!/usr/bin/env python3
'''Hackathon Time Capsule: seal, verify and open CAPSULE.md.
Standard library only, no network. Author: AVemmos'''
import argparse, calendar, codecs, hashlib, json, os, subprocess, sys
from datetime import date, datetime, timezone

FENCE, END = '```capsule', '```'
FOLD = '--- folded in rot13 below this line ---'
ASKS = (('hope', 'WHAT WE HOPE STILL WORKS'), ('tell', 'WHAT WE WOULD TELL OURSELVES'),
        ('prediction', 'OUR ONE PREDICTION'))


def add_months(d, n):
    m = d.month - 1 + n
    y, m = d.year + m // 12, m % 12 + 1
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def parse_dates(lines):
    out = []
    for s in lines:
        s = s.strip()
        if s.endswith('Z'):
            s = s[:-1] + '+00:00'
        try:
            t = datetime.fromisoformat(s)
        except ValueError:
            continue
        out.append(t if t.tzinfo else t.replace(tzinfo=timezone.utc))
    return out


def git_dates():
    try:
        r = subprocess.run(['git', 'log', '--format=%aI'], stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, universal_newlines=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    return parse_dates(r.stdout.splitlines()) if r.returncode == 0 else None


def facts(dates, source):
    if not dates:
        return ['commits: not counted (no git data)']
    f = lambda t: t.isoformat(timespec='minutes')
    return ['commits: %d' % len(dates), 'first commit: ' + f(min(dates)),
            'last commit: ' + f(max(dates)), 'counted from: ' + source]


def clean(s):
    return str(s or '').replace('```', "'''").strip()


def one(s, fallback):
    return ' '.join(clean(s).split()) or fallback


def letter_text(team, a):
    parts = ['Dear ' + team + ',']
    if clean(a.get('letter')):
        parts.append(clean(a.get('letter')))
    for key, title in ASKS:
        parts.append(title + '\n' + (clean(a.get(key)) or '(left blank)'))
    return '\n\n'.join(parts)


def rot(s):
    return codecs.encode(s, 'rot_13')


def norm(lines):
    return '\n'.join(l.rstrip() for l in lines).strip('\n')


def seal_of(body):
    return hashlib.sha256(norm(body.splitlines()).encode('utf-8')).hexdigest()


def build(team, project, answers, dates, source, today, months=6):
    team, project = one(team, 'the team'), one(project, 'our project')
    open_on = add_months(today, months)
    head = ['team: ' + team, 'project: ' + project, 'sealed: ' + today.isoformat(),
            'open on: ' + open_on.isoformat()] + facts(dates, source)
    body = norm('\n'.join(head + [FOLD, rot(letter_text(team, answers))]).splitlines())
    seal = seal_of(body)
    md = '\n'.join([
        '# Time Capsule: ' + project, '',
        'Sealed by %s on %s. **Open on %s.**' % (team, today.isoformat(), open_on.isoformat()), '',
        'The letter is folded in ROT13 so nobody reads it by accident. That is wax, not a lock.',
        'To open: `python3 capsule.py open`. To check the seal: `python3 capsule.py verify`.', '',
        FENCE, body, END, '', 'SEAL sha256: ' + seal, ''])
    return md, seal, open_on


def read(md):
    lines = [l.rstrip() for l in md.replace('\r\n', '\n').split('\n')]
    try:
        i = lines.index(FENCE)
        j = lines.index(END, i + 1)
    except ValueError:
        return None
    body, stored = norm(lines[i + 1:j]), ''
    for l in lines[j + 1:]:
        if l.startswith('SEAL sha256:'):
            stored = l.split(':', 1)[1].strip()
    head, _, folded = body.partition('\n' + FOLD + '\n')
    info = dict(l.split(': ', 1) for l in head.split('\n') if ': ' in l)
    return {'body': body, 'stored': stored, 'head': head, 'info': info, 'letter': rot(folded)}


def check(cap, kept=''):
    now, kept = seal_of(cap['body']), (kept.split() or [''])[-1].lower()
    if now != cap['stored']:
        return 'SEAL: broken (the capsule text changed after sealing)'
    if kept and kept != now:
        return 'SEAL: does not match the seal you kept (text and seal line were both changed)'
    return 'SEAL: intact, matches ' + ('the seal you kept' if kept else 'the seal line in this file (the only copy checked)')


def opening(cap, today, early=False):
    try:
        due = date.fromisoformat(cap['info'].get('open on', ''))
    except ValueError:
        return None, 'This capsule has no readable open-on date.'
    left = (due - today).days
    days = lambda n: '%d day%s' % (n, '' if n == 1 else 's')
    if left > 0 and not early:
        return None, ('Too early by %s: open on %s. The snow is still settling. '
                      '(Nothing stops you: add --early.)' % (days(left), due.isoformat()))
    if left > 0:
        return cap['letter'], 'Opened %s early. No judgement.' % days(left)
    return cap['letter'], 'Opened on time, %s after the date.' % days(-left)


def selftest():
    d0, early = date(2025, 8, 31), date(2025, 9, 1)
    ans = {'hope': 'The voting step.', 'tell': 'Sleep more.',
           'prediction': 'We ship ```v2```.', 'letter': 'We built it in two days.'}
    dts = parse_dates(['2025-12-19T17:48:00-08:00', '2025-12-18T10:12:00+01:00',
                       'nonsense', '2025-12-18T12:00:00Z'])
    md, seal, open_on = build('Snow Day Crew', 'Snow Day Planner', ans, dts, 'test', d0)
    cap = read(md)
    other = read(build('Snow Day Crew', 'Snow Day Planner', {'hope': 'x'}, dts, 'test', d0)[0])
    bare = build('T', 'P', {}, None, 'x', d0)[0]
    tests = [
        ('six months from 31 Aug lands on 28 Feb', open_on == date(2026, 2, 28)),
        ('junk date lines are skipped', len(dts) == 3),
        ('first commit is the earliest across time zones', 'first commit: 2025-12-18T10:12+01:00' in md),
        ('last commit is the latest', 'last commit: 2025-12-19T17:48-08:00' in md),
        ('letter is folded in the file', 'Sleep more.' not in md and rot('Sleep more.') in md),
        ('letter unfolds exactly', cap['letter'] == letter_text('Snow Day Crew', ans)),
        ('fresh seal is intact', check(cap).startswith('SEAL: intact')),
        ('an edit breaks the seal', 'broken' in check(read(md.replace('commits: 3', 'commits: 300')))),
        ('a kept seal catches a re-sealed capsule', 'does not match' in check(other, seal)),
        ('a kept seal matches the original', check(cap, 'SEAL sha256: ' + seal.upper()).endswith('you kept')),
        ('Windows line endings keep the seal', check(read(md.replace('\n', '\r\n'))).startswith('SEAL: intact')),
        ('too early: the letter stays shut', opening(cap, early)[0] is None),
        ('--early opens it and says so', opening(cap, early, True) == (cap['letter'], 'Opened 180 days early. No judgement.')),
        ('it opens on the date', opening(cap, open_on)[0] == cap['letter']),
        ('no git data: nothing is estimated', 'commits: not counted' in bare),
        ('blank answers stay blank', '(left blank)' in read(bare)['letter']),
    ]
    bad = [n for n, ok in tests if not ok]
    for n in bad:
        print('FAIL: ' + n)
    print('SELFTEST: %d/%d' % (len(tests) - len(bad), len(tests)))
    return 1 if bad else 0


def main(argv=None):
    p = argparse.ArgumentParser(description='Hackathon Time Capsule')
    p.add_argument('cmd', nargs='?', choices=['seal', 'verify', 'open'])
    p.add_argument('file', nargs='?', default='CAPSULE.md')
    p.add_argument('--team', default='')
    p.add_argument('--project', default='')
    p.add_argument('--answers', help='JSON file: hope, tell, prediction, optional letter')
    p.add_argument('--months', type=int, default=6)
    p.add_argument('--log', help='file of ISO commit dates, one per line (no git)')
    p.add_argument('--kept', default='', help='seal you kept elsewhere')
    p.add_argument('--early', action='store_true')
    p.add_argument('--force', action='store_true')
    p.add_argument('--selftest', action='store_true')
    a = p.parse_args(argv)
    if a.selftest:
        return selftest()
    if not a.cmd:
        p.print_help()
        return 2
    if a.cmd == 'seal':
        if os.path.exists(a.file) and not a.force:
            print('A capsule is already buried at %s. Nothing written (--force replaces it).' % a.file)
            return 1
        answers = {}
        if a.answers:
            with open(a.answers, encoding='utf-8') as f:
                answers = json.load(f)
        if not isinstance(answers, dict):
            answers = {}
        if a.log:
            with open(a.log, encoding='utf-8') as f:
                dates, source = parse_dates(f), 'pasted log, trusted as given'
        else:
            dates, source = git_dates(), 'git log, dates only'
        md, seal, open_on = build(a.team, a.project, answers, dates, source,
                                  date.today(), max(1, min(a.months, 120)))
        with open(a.file, 'w', encoding='utf-8', newline='\n') as f:
            f.write(md)
        print('CAPSULE: sealed %s | open on %s | %s' % (a.file, open_on.isoformat(), facts(dates, source)[0]))
        print('SEAL sha256: ' + seal)
        print('Keep the SEAL line somewhere else too (team chat, a commit message).')
        return 0
    try:
        with open(a.file, encoding='utf-8') as f:
            cap = read(f.read())
    except OSError:
        cap = None
    if not cap:
        print('No capsule found at %s.' % a.file)
        return 1
    print(check(cap, a.kept))
    if a.cmd == 'open':
        print(cap['head'])
        letter, note = opening(cap, date.today(), a.early)
        print(note)
        if letter:
            print('\n' + letter)
    return 0


if __name__ == '__main__':
    sys.exit(main())
