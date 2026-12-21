#!/usr/bin/env python3
"""quote_check.py: is every quotation in a draft word for word in your sources?
Standard library only. No network, writes no files. Author: AVemmos"""
import argparse, json, os, re, sys, unicodedata
from difflib import SequenceMatcher as SM

TR = str.maketrans('\u2018\u2019\u201c\u201d\u2013', '\'\'""-')
DASH = re.compile(r'\s*(?:\u2014|--+)\s*')
EDGE = ' .,;:!?"\'*_'
ELL = re.compile(r'\s*(?:\[\s*(?:\.{3}|\u2026)\s*\]|\.{3}|\u2026)\s*')
QRE = re.compile(r'"([^"\n]+(?:\n[^"\n]+)*)"|\u201c([^\u201c\u201d\n]+(?:\n[^\u201c\u201d\n]+)*)\u201d')
GAP = 40


def fix(s):
    return DASH.sub(' - ', unicodedata.normalize('NFKC', s).translate(TR))


def clean(s, icase=False):
    s = ' '.join(fix(s).split()).strip(EDGE)
    return s.lower() if icase else s


def source(name, text, icase=False):
    out, ln = [], []
    for i, line in enumerate(text.splitlines(), 1):
        for ch in fix(line) + ' ':
            if ch.isspace():
                if out and out[-1] == ' ':
                    continue
                ch = ' '
            out.append(ch)
            ln.append(i)
    s = ''.join(out).lower() if icase else ''.join(out)
    return name, s, ln, SM(None, '', s, autojunk=False)


def extract(text, blockq=True):
    lines, bq, fence = text.split('\n'), [], False
    for i, l in enumerate(lines):
        s = l.strip()
        mark = s.startswith(('```', '~~~'))
        if mark:
            fence = not fence
        if mark or fence:
            lines[i] = ''
        elif blockq and s.startswith('>'):
            lines[i] = ''
            t = s.lstrip('> ').strip()
            if t and not t.startswith(('[!', '\u2014', '\u2013', '--')):
                if bq and bq[-1][2] == i:
                    bq[-1][1] += ' ' + t
                    bq[-1][2] = i + 1
                else:
                    bq.append([i + 1, t, i + 1])
        else:
            lines[i] = re.sub(r'`[^`]*`|<[^>]*>', ' ', l)
    body = '\n'.join(lines)
    got = [(body[:m.start()].count('\n') + 1, m.group(m.lastindex)) for m in QRE.finditer(body)]
    return sorted(got + [(a, b) for a, b, _ in bq], key=lambda q: q[0])


def at(s, k):
    return s[k] if 0 <= k < len(s) else ' '


def inside(x, c, y):
    # x: edge character of the quote, c: its neighbour in the source, y: the one beyond
    return x.isalnum() and (c.isalnum() or (c in "-'" and y.isalnum()) or (c in '.,' and x.isdigit() and y.isdigit()))


def wfind(s, seg, pos=0):
    # like s.find, but a hit that starts or ends inside a word or number does not count
    i = s.find(seg, pos)
    while i >= 0:
        j = i + len(seg)
        if not (inside(seg[0], at(s, i - 1), at(s, i - 2)) or inside(seg[-1], at(s, j), at(s, j + 1))):
            return i
        i = s.find(seg, i + 1)
    return -1


def near(seg, srcs):
    best = (0.0, '', 0, '')
    for name, s, ln, sm in srcs:
        sm.set_seq1(seg)
        m = sm.find_longest_match(0, len(seg), 0, len(s))
        if m.size < 8:
            continue
        pad = len(seg) // 4 + 8
        lo = max(0, m.b - m.a - pad)
        win = s[lo:m.b - m.a + len(seg) + pad]
        bl = [b for b in SM(None, seg, win, autojunk=False).get_matching_blocks() if b.size]
        bl = [b for b in bl if b.size > 2] or bl
        cs = max(lo, lo + bl[0].b - bl[0].a)
        ce = min(len(s), lo + bl[-1].b + len(seg) - bl[-1].a)
        r = SM(None, seg, s[cs:ce], autojunk=False).ratio()
        if r > best[0]:
            while cs < ce and s[cs] == ' ':
                cs += 1
            while cs > 0 and s[cs - 1] != ' ':
                cs -= 1
            while ce < len(s) and s[ce - 1] != ' ' and s[ce] != ' ':
                ce += 1
            best = (r, name, ln[min(cs, len(ln) - 1)], s[cs:ce].strip(EDGE))
    return best


def check(segs, srcs, thr=0.85):
    for name, s, ln, _ in srcs:
        pos, hits = 0, []
        for seg in segs:
            i = wfind(s, seg, pos)
            if i < 0:
                break
            pos = i + len(seg)
            hits.append((i, pos))
        else:
            lines = [ln[min(h[0], len(ln) - 1)] for h in hits]
            gap = max([len(s[hits[k][1]:hits[k + 1][0]].split()) for k in range(len(hits) - 1)] or [0])
            note = ['elided: about %d source words lie between pieces; read those lines together' % gap] if gap > GAP else []
            return 'FOUND', name, lines, note
    notes, where = [], None
    for seg in segs:
        ex = [(n, ln[min(i, len(ln) - 1)]) for n, s, ln, _ in srcs for i in [wfind(s, seg)] if i >= 0]
        if ex:
            where = where or ex[0]
            continue
        r, name, line, cand = near(seg, srcs)
        if r < thr:
            return ('MISSING', name, [line], []) if r >= 0.6 else ('MISSING', '', [], [])
        where = where or (name, line)
        a, b = seg.split(), cand.split()
        for t, i, j, k, l in SM(None, a, b, autojunk=False).get_opcodes():
            if t != 'equal':
                notes.append('draft "%s" | source "%s"' % (' '.join(a[i:j]) or '(nothing)', ' '.join(b[k:l]) or '(nothing)'))
    return 'NEAR', where[0], [where[1]], notes or ['pieces found, but not together in this order']


def run(draft, srcs, minw=3, thr=0.85, icase=False, blockq=True, exclude=()):
    rows, skipped, excl = [], [], []
    ex = [' '.join(fix(e).split()) for e in exclude if e.strip()]
    for line, raw in extract(draft, blockq):
        segs = [c for c in (clean(p, icase) for p in ELL.split(raw)) if c]
        raw = ' '.join(raw.split())
        flat = ' '.join(fix(raw).split())
        if any(e in flat for e in ex):
            excl.append(raw)
        elif not segs or sum(len(x.split()) for x in segs) < minw:
            skipped.append(raw)
        else:
            st, name, lines, notes = check(segs, srcs, thr)
            rows.append({'status': st, 'draft_line': line, 'quote': raw, 'source': name, 'source_lines': lines, 'notes': notes})
    n = [sum(r['status'] == k for r in rows) for k in ('FOUND', 'NEAR', 'MISSING')]
    head = 'QUOTES: %d of %d found | near %d | missing %d' % (n[0], len(rows), n[1], n[2]) if rows else 'QUOTES: none checked'
    tail = ' | skipped %d short | excluded %d | sources %d%s' % (len(skipped), len(excl), len(srcs), ' | case ignored' if icase else '')
    return rows, skipped, excl, head + tail


def report(rows, skipped, excl, summary, minw):
    for r in rows:
        q = r['quote'] if len(r['quote']) <= 70 else r['quote'][:67] + '...'
        loc = '-'
        if r['source']:
            loc = r['source'] + ':' + ','.join(str(x) for x in r['source_lines'])
            if r['status'] == 'MISSING':
                loc = 'closest ' + loc
        print('%-7s draft:%-4d %s  "%s"' % (r['status'], r['draft_line'], loc, q))
        for d in r['notes']:
            print('        ' + d)
    if skipped:
        print('SKIPPED (under %d words, not checked): %s' % (minw, ' ; '.join(skipped)))
    if excl:
        print('EXCLUDED (marked as not quotations, not checked): %s' % ' ; '.join(excl))
    print(summary)


def selftest():
    S = ('Maria said: I would pay for this today,\nif it worked offline. Gate B12 opens at 9:40.\n\n'
         'It saved me two hours every single week.\n'
         'Sam was unable to help us today \u2014 he lost 15 hours of notes.\n'
         + 'Filler talk goes here.\n' * 12 + 'The demo ran on stage at last.')
    d = ('She told us \u201cI would pay for this today, if it worked offline.\u201d\n'
         'Draft says "Gate B21 opens at 9:40" here.\nAnd "nobody ever said this sentence at all".\n'
         'A "short one" here.\n```\nx = "inside a code fence"\n```\n'
         'Also "I would pay ... worked offline," she said.\n'
         '> it saved me two hours every single week.\n> -- Maria\n'
         'Sam was "able to help us today" and lost "5 hours of notes".\n'
         'He said "us today -- he lost" it.\nTry "Start a timer for me" first.\n'
         'Far: "It saved me ... ran on stage at last".\n')
    src, EX = [source('notes.md', S)], ['Start a timer']
    rows, sk, ex, summ = run(d, src, exclude=EX)
    low = run(d, [source('n', S, True)], icase=True, exclude=EX)[3]
    tests = [
        ('statuses', [r['status'] for r in rows] == ['FOUND', 'NEAR', 'MISSING', 'FOUND', 'NEAR', 'NEAR', 'NEAR', 'FOUND', 'FOUND']),
        ('wrapped text and curly quotes found at source line 1', rows[0]['source_lines'] == [1]),
        ('near shows the changed word and its line', rows[1]['notes'] == ['draft "B21" | source "B12"'] and rows[1]['source_lines'] == [2]),
        ('missing has no location', rows[2]['source'] == ''),
        ('short quote listed, not checked', sk == ['short one']),
        ('fenced code ignored', not any('fence' in r['quote'] for r in rows)),
        ('elided quote: one source line per piece', rows[3]['source_lines'] == [1, 2] and not rows[3]['notes']),
        ('blockquote read, attribution dropped', rows[4]['notes'] == ['draft "it" | source "It"']),
        ('quote cut out of a word is NEAR', rows[5]['notes'] == ['draft "able" | source "unable"']),
        ('quote cut out of a number is NEAR', rows[6]['notes'] == ['draft "5" | source "15"']),
        ('em dash and -- read alike', rows[7]['source_lines'] == [5]),
        ('far-apart pieces carry a note', rows[8]['source_lines'] == [4, 18] and len(rows[8]['notes']) == 1),
        ('excluded span listed, not checked', ex == ['Start a timer for me']),
        ('summary line', summ == 'QUOTES: 4 of 9 found | near 4 | missing 1 | skipped 1 short | excluded 1 | sources 1'),
        ('without --exclude that span is MISSING', run(d, src)[3].startswith('QUOTES: 4 of 10 found | near 4 | missing 2')),
        ('--ignore-case', low.startswith('QUOTES: 5 of 9 found | near 3') and low.endswith('case ignored')),
        ('pieces out of order are not FOUND', check(['worked offline', 'I would pay'], src)[0] == 'NEAR'),
        ('whole words only', wfind('lost 15 hours', '5 hours') == wfind('about 1.5 hours', '5 hours') == wfind('a self-hosted app', 'hosted app') == -1
         and wfind('unable to, able to', 'able to') == 11),
    ]
    for name, ok in tests:
        print('%s  %s' % ('ok  ' if ok else 'FAIL', name))
    good = sum(ok for _, ok in tests)
    print('SELFTEST %d/%d' % (good, len(tests)))
    return 0 if good == len(tests) else 1


def main():
    try:
        sys.stdout.reconfigure(errors='replace')
    except Exception:
        pass
    ap = argparse.ArgumentParser(description='Check that quotations in DRAFT appear word for word in the SOURCE files.')
    ap.add_argument('draft', nargs='?')
    ap.add_argument('sources', nargs='*')
    ap.add_argument('--exclude', action='append', default=[], metavar='TEXT',
                    help='leave out quoted spans containing TEXT (not quotations); repeatable')
    ap.add_argument('--min-words', type=int, default=3)
    ap.add_argument('--near', type=float, default=0.85)
    ap.add_argument('--ignore-case', action='store_true')
    ap.add_argument('--no-blockquotes', action='store_true')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.draft or not a.sources:
        ap.error('give a draft file and at least one source file')
    if any(os.path.abspath(p) == os.path.abspath(a.draft) for p in a.sources):
        ap.error('the draft cannot be one of its own sources')
    try:
        read = lambda p: open(p, encoding='utf-8-sig', errors='replace').read()
        draft = read(a.draft)
        srcs = [source(p, read(p), a.ignore_case) for p in a.sources]
    except OSError as e:
        print('ERROR: %s' % e, file=sys.stderr)
        return 2
    rows, skipped, excl, summary = run(draft, srcs, a.min_words, a.near, a.ignore_case, not a.no_blockquotes, a.exclude)
    if a.json:
        print(json.dumps({'summary': summary, 'quotes': rows, 'skipped': skipped, 'excluded': excl}, indent=1))
    else:
        report(rows, skipped, excl, summary, a.min_words)
    if not rows:
        return 2
    return 0 if all(r['status'] == 'FOUND' for r in rows) else 1


if __name__ == '__main__':
    sys.exit(main())
