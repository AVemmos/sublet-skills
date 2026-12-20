#!/usr/bin/env python3
# bullets_check.py - check PORTFOLIO.md against its sources.
# Standard library only, no network; reads files, writes nothing. Author: AVemmos
import argparse
import re
import sys

CLAIMS = set('users customers clients won winner winning prize award awarded revenue production '
             'scaled scalable thousands millions ranked accuracy faster reduced increased improved led'.split())
INTEG = set('integrated integrating integrates used using uses called calling calls connected wired '
            'orchestrated bought purchased third-party'.split())
NUM = re.compile(r'(?<![A-Za-z0-9])\d(?:[\d,.]*\d)?')

SRC = 'Snow Day Planner. Group vote on a ski day. Team of 2. Ran end to end 3 times.\nfeat: add voting step'
B1 = 'Built the group voting step for Snow Day Planner in a team of 2.'
GOOD = '\n'.join([
    '# Portfolio piece: Snow Day Planner',
    '## Resume bullets',
    '- ' + B1,
    '- Integrated Roamie (sharanya36) to draft the day plan from live conditions.',
    '- Ran the full flow end to end 3 times before the demo.',
    '## Project entry',
    'Snow Day Planner helps a group vote on a ski day. I built the voting step; Roamie by sharanya36 writes the plan.',
    '## Built versus bought',
    '- Built: voting step (my_label)',
    '- Bought: Roamie (sharanya36) - day plan',
]) + '\n'


def nums(text):
    return {m.group().replace(',', '') for m in NUM.finditer(text)}


def words(text):
    return re.findall(r'[a-z][a-z-]*', text.lower())


def sections(md):
    out, name = {}, None
    for line in md.splitlines():
        if line.startswith('## '):
            name = line[3:].strip().lower()
            out[name] = []
        elif name:
            out[name].append(line)
    return out


def find(secs, start):
    for key, lines in secs.items():
        if key.startswith(start):
            return lines
    return None


def check(md, src):
    secs, flags, bought = sections(md), [], []
    rb, pe, bb = find(secs, 'resume'), find(secs, 'project'), find(secs, 'built')
    bullets = [l.strip()[2:].strip() for l in (rb or []) if l.strip()[:2] in ('- ', '* ')]
    entry = ' '.join(l.strip() for l in (pe or []) if l.strip())
    if len(bullets) != 3:
        flags.append('FORMAT: %d resume bullets, expected 3' % len(bullets))
    if pe is None:
        flags.append('FORMAT: section missing: ## Project entry')
    if bb is None:
        flags.append('FORMAT: section missing: ## Built versus bought')
    for l in (bb or []):
        t = l.strip().lstrip('-* ').strip()
        if t.lower().startswith('bought') and ':' in t:
            item = t.split(':', 1)[1].strip()
            if item.lower().rstrip('.') in ('', 'none', 'nothing'):
                continue
            m = re.match(r'(.+?)\s*\(([^()]+)\)', item)
            if m:
                bought.append((m.group(1).strip(), m.group(2).strip()))
            else:
                flags.append('SELLER: bought line has no (seller label): ' + item)
    snums, swords = nums(src), set(words(src))
    parts = [('bullet %d' % (i + 1), b, 25) for i, b in enumerate(bullets)]
    if entry:
        parts.append(('project entry', entry, 60))
    counts = []
    for label, text, limit in parts:
        n = len(text.split())
        counts.append(n)
        if n > limit:
            flags.append('LENGTH %s: %d words, limit %d' % (label, n, limit))
        for x in sorted(nums(text) - snums):
            flags.append('NUMBER %s: %s is not in the sources' % (label, x))
        tw = set(words(text))
        for w in sorted((tw & CLAIMS) - swords):
            flags.append('CLAIM %s: word not in the sources: %s' % (label, w))
        low = text.lower()
        for name, seller in bought:
            named = re.search(r'(?<![a-z0-9])%s(?![a-z0-9])' % re.escape(name.lower()), low)
            if named and seller.lower() not in low and not (tw & INTEG):
                flags.append('CREDIT %s: names %s without seller label %s or a word like integrated'
                             % (label, name, seller))
    return flags, re.findall(r'\[TODO[^\]]*\]', md), counts, bought


def selftest():
    def fl(old, new):
        return check(GOOD.replace(old, new), SRC)[0]

    def has(flags, start):
        return any(f.startswith(start) for f in flags)

    tests = [
        check(GOOD, SRC)[0] == [],
        check(GOOD, SRC)[3] == [('Roamie', 'sharanya36')],
        has(fl('3 times', '30 times'), 'NUMBER bullet 3: 30 '),
        has(fl('in a team of 2.', 'for 2 users.'), 'CLAIM bullet 1: word not in the sources: users'),
        has(fl('Integrated Roamie (sharanya36)', 'Built Roamie'), 'CREDIT bullet 2: '),
        fl('Integrated Roamie (sharanya36)', 'Integrated Roamie') == [],
        has(fl(B1, 'step ' * 26), 'LENGTH bullet 1: 26 '),
        has(fl('Roamie (sharanya36) - day plan', 'Roamie - day plan'), 'SELLER: '),
        check(GOOD + '[TODO: link]\n', SRC)[1] == ['[TODO: link]'],
        has(fl('- Ran the full flow end to end 3 times before the demo.\n', ''), 'FORMAT: 2 resume bullets'),
        nums('python3 v2 1,500.50 40% 2025-12-18') == {'1500.50', '40', '2025', '12', '18'},
    ]
    print('selftest: %d/%d passed' % (sum(tests), len(tests)))
    return 0 if all(tests) else 1


def die(msg):
    print('bullets_check: ' + msg, file=sys.stderr)
    sys.exit(2)


def read(path):
    try:
        with open(path, encoding='utf-8', errors='replace') as f:
            return f.read()
    except OSError as e:
        die('cannot read %s (%s)' % (path, e.strerror or e))


def main():
    try:
        sys.stdout.reconfigure(errors='replace')
    except Exception:
        pass
    ap = argparse.ArgumentParser(description='Check PORTFOLIO.md against its sources.')
    ap.add_argument('portfolio', nargs='?', default='PORTFOLIO.md')
    ap.add_argument('--sources', nargs='+', default=[], metavar='FILE')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.sources:
        die('name at least one source file, e.g. --sources README.md portfolio_sources.txt')
    if a.portfolio in a.sources:
        die('the portfolio file cannot be its own source; put it before --sources')
    md = read(a.portfolio)
    src = '\n'.join(read(p) for p in a.sources)
    flags, todos, counts, bought = check(md, src)
    print('PORTFOLIO CHECK | sources: ' + ', '.join(a.sources))
    print('words per part: %s | bought components: %d'
          % (', '.join(map(str, counts)) or 'none', len(bought)))
    for f in flags:
        print('FLAG ' + f)
    for t in todos:
        print('TODO ' + t)
    print('RESULT: %d flag(s), %d TODO(s) | exact matching against the sources, not a truth check'
          % (len(flags), len(todos)))
    return 1 if flags else 0


if __name__ == '__main__':
    sys.exit(main())
