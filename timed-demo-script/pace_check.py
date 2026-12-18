#!/usr/bin/env python3
'''pace_check.py: time a demo script against a speaking pace.
Standard library only, no network, writes no files. Author: AVemmos.
Usage: python3 pace_check.py script.md --sellers label1,label2 [--wpm 140]
Use - instead of a file name to read the script from stdin.'''
import argparse
import re
import sys

KEYS = ('DO', 'SAY', 'CREDIT', 'SHOW-CREDIT', 'LIVE', 'FALLBACK', 'PAUSE')
MARK = re.compile(r'\[\[PASTE:[^\]]*\]\]')
VER = re.compile(r'^#+\s*VERSION\s+(\d+)\s*s', re.I)
BEAT = re.compile(r'^\[BEAT\s+(\S+)\s*\|\s*(.*?)\s*\|\s*(\d+)\s*s\s*\]', re.I)
LINE = re.compile(r'^(%s)\s*:\s*(.*)$' % '|'.join(KEYS))
SAMPLE = '''## VERSION 30s
[BEAT 1 | Hook | 10s]
DO: Show the title.
SAY: one two three four five six seven eight nine ten
[BEAT 2 | Live call | 20s]
LIVE: Roamie (sharanya36)
PAUSE: 5s
SAY: Here is the plan [[PASTE: Roamie reply]]
CREDIT: Roamie is built by sharanya36.
FALLBACK: This is the reply saved from our earlier run.
## VERSION 20s
[BEAT 1 | Rush | 20s]
LIVE: Weather (dbakhru)
SAY: ''' + 'word ' * 70


def parse(text):
    versions, ver, beat, key = [], None, None, None
    for raw in text.splitlines():
        s = raw.strip().lstrip('*- ').replace('**', '')
        m = VER.match(s)
        if m:
            ver = {'limit': int(m.group(1)), 'beats': []}
            versions.append(ver)
            beat = key = None
            continue
        m = BEAT.match(s)
        if m and ver is not None:
            beat = {'id': m.group(1), 'title': m.group(2), 'budget': int(m.group(3)), 'pause': 0}
            beat.update({k: '' for k in KEYS})
            ver['beats'].append(beat)
            key = None
            continue
        if s.startswith('#'):
            beat = key = None
        if beat is None:
            continue
        m = LINE.match(s)
        if m:
            key, val = m.group(1), m.group(2)
            if key == 'PAUSE':
                n = re.search(r'\d+', val)
                beat['pause'] += int(n.group()) if n else 0
                key = None
            else:
                beat[key] = (beat[key] + ' ' + val).strip()
        elif not s:
            key = None
        elif key:
            beat[key] += ' ' + s
    return versions


def words(text, mw):
    marks = len(MARK.findall(text))
    plain = MARK.sub(' ', text)
    return sum(1 for t in plain.split() if re.search(r'\w', t)) + marks * mw, marks


def has_label(label, text):
    pat = r'(?<![A-Za-z0-9_])%s(?![A-Za-z0-9_])' % re.escape(label)
    return re.search(pat, text, re.I) is not None


def check(versions, wpm, sellers, mw):
    out, problems = [], []
    for v in versions:
        tag = '%ds version' % v['limit']
        out.append('== %s (pace %d wpm) ==' % (tag, wpm))
        total, marks, credits = 0.0, 0, ''
        if not v['beats']:
            problems.append('%s: no [BEAT n | title | Ns] lines found' % tag)
        for b in v['beats']:
            w, k = words(b['SAY'] + ' ' + b['CREDIT'], mw)
            sec = w * 60.0 / wpm + b['pause']
            total += sec
            marks += k
            credits += ' %s %s' % (b['CREDIT'], b['SHOW-CREDIT'])
            note = 'ok' if sec <= b['budget'] else 'over its beat budget'
            if b['LIVE'] and not b['FALLBACK']:
                note += '; NO FALLBACK'
                problems.append('%s: NO FALLBACK for live beat %s' % (tag, b['id']))
            out.append('  beat %s %s: %d words, %.1fs of %ds  [%s]' % (b['id'], b['title'], w, sec, b['budget'], note))
        planned = sum(b['budget'] for b in v['beats'])
        if planned > v['limit']:
            problems.append('%s: BEAT BUDGETS add up to %ds' % (tag, planned))
        if total > v['limit']:
            problems.append('%s: OVER LIMIT, %.1fs of speech and pauses' % (tag, total))
            state = 'OVER'
        else:
            state = 'TIGHT, under 10 percent spare' if total > 0.9 * v['limit'] else 'ok'
        out.append('  total %.1fs of %ds  [%s]' % (total, v['limit'], state))
        for s in sellers:
            if not has_label(s, credits):
                problems.append('%s: MISSING CREDIT for %s' % (tag, s))
        if marks:
            out.append('  reminder: %d PASTE marker(s) unfilled, counted as %d words each' % (marks, mw))
    out += ['PROBLEM  ' + p for p in problems]
    return out, problems


def selftest():
    vs = parse(SAMPLE)
    _, probs = check(vs, 140, ['sharanya36'], 8)
    b = vs[0]['beats'][1] if len(vs) == 2 else None
    tests = [
        len(vs) == 2,
        b is not None and words(b['SAY'] + ' ' + b['CREDIT'], 8) == (17, 1),
        b is not None and b['pause'] == 5,
        len(probs) == 3,
        any('MISSING CREDIT' in p for p in probs),
        any('NO FALLBACK' in p for p in probs),
        any('OVER LIMIT' in p for p in probs),
        has_label('zap', 'built by zap.') and not has_label('zap', 'zapper built it'),
    ]
    print('selftest: %d/%d checks passed' % (sum(tests), len(tests)))
    return 0 if all(tests) else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('file', nargs='?', help='script file, or - for stdin')
    ap.add_argument('--wpm', type=int, default=140, help='speaking pace, default 140')
    ap.add_argument('--sellers', default='', help='comma-separated seller labels that need a credit')
    ap.add_argument('--marker-words', type=int, default=8, help='words assumed per unfilled PASTE marker')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.file:
        ap.error('give a script file, or - for stdin')
    if a.wpm < 60:
        ap.error('--wpm must be 60 or more')
    text = sys.stdin.read() if a.file == '-' else open(a.file, encoding='utf-8').read()
    versions = parse(text)
    if not versions:
        print('No ## VERSION <n>s heading found; see script_template.md')
        return 2
    sellers = [s.strip() for s in a.sellers.split(',') if s.strip()]
    lines, problems = check(versions, a.wpm, sellers, a.marker_words)
    print('\n'.join(lines))
    print('RESULT: %s' % ('PASS' if not problems else '%d problem(s) to fix' % len(problems)))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
