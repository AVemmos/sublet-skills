#!/usr/bin/env python3
'''Still Standing: list the agent1q... addresses a repo depends on and whether
each call site has a handler, replay or timeout near it. Static scan only:
standard library, no network, never calls an agent. Author: AVemmos'''
import argparse, json, os, re, sys, tempfile, time

ADDR = re.compile(r'agent1q[a-z0-9]{20,80}')
ASSIGN = re.compile(r'^\s*(?:export\s+)?(?:(?:const|let|var)\s+)?([A-Za-z_]\w*)\s*(?::[^=]+)?=(?!=)')
IGNORE = re.compile(r'^\s*(from\s|import\s|export\s*\{|#|//|\*|.*\brequire\()')
ENV = re.compile(r'getenv|environ|process\.env')
STR = re.compile(r'[\x22\x27]([^\x22\x27]*[A-Za-z]{3}[^\x22\x27]*)[\x22\x27]')
SIGNALS = [('handler', re.compile(r'\bexcept\b|\bcatch\b|\.catch\(|\brescue\b|fallback|on_?error', re.I)),
           ('replay', re.compile(r'guarded\(|safety_net|replay|demo_cache', re.I)),
           ('timeout', re.compile(r'timeout|wait_for|AbortController|deadline', re.I)),
           ('retry', re.compile(r'retr(y|ies)', re.I))]
SKIP = {'.git', 'node_modules', 'venv', '.venv', 'env', '__pycache__', 'dist', 'build', '.next', 'target', 'site-packages'}
CODE = {'.py', '.js', '.ts', '.jsx', '.tsx', '.mjs', '.cjs', '.go', '.rs', '.java', '.rb', '.sh'}
NAMES = ('listing', 'listing_name', 'name', 'title')
SELLERS = ('seller', 'seller_label', 'creator_label', 'creator')
MARK = '<!-- written by still_standing.py; rerun to refresh -->'


class Problem(ValueError):
    pass


def is_code(f):
    return os.path.splitext(f)[1].lower() in CODE


def read(root, skip):
    files = {}
    for d, dirs, names in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x not in SKIP)
        for n in sorted(names):
            p = os.path.join(d, n)
            if os.path.abspath(p) in skip:
                continue
            try:
                with open(p, 'rb') as fh:
                    raw = fh.read(1500000)
            except OSError:
                continue
            if b'\0' not in raw[:4000]:
                files[os.path.relpath(p, root).replace(os.sep, '/')] = raw.decode('utf-8', 'replace').splitlines()
    return files


def site(f, lines, i, w):
    sig, text = [], ''
    for name, rx in SIGNALS:
        for j in range(max(0, i - w), min(len(lines), i + w + 1)):
            m = rx.search(lines[j])
            if not m:
                continue
            sig.append(name)
            if name == 'handler':
                for c in [lines[j][m.end():]] + lines[j + 1:j + 4]:
                    s = STR.search(c)
                    if s and not ADDR.search(s.group(1)):
                        text = s.group(1).strip()[:120]
                        break
            break
    status = 'guarded' if {'handler', 'replay'} & set(sig) else 'partial' if sig else 'bare'
    return {'file': f, 'line': i + 1, 'status': status, 'signals': sig, 'text': text}


def scan(root, window=8, skip=()):
    files = read(root, {os.path.abspath(p) for p in skip})
    agents, names, local = {}, {}, {}

    def rec(a):
        return agents.setdefault(a, {'defs': [], 'sites': [], 'refs': [], 'mentions': []})
    for f, lines in files.items():
        for i, ln in enumerate(lines):
            if 'agent1q' not in ln:
                continue
            found = list(dict.fromkeys(ADDR.findall(ln)))
            m = ASSIGN.match(ln) if is_code(f) and len(found) == 1 else None
            for a in found:
                before = ln.split(a)[0]
                call = '(' in before and not ENV.search(before)
                if not is_code(f):
                    rec(a)['mentions'].append('%s:%d' % (f, i + 1))
                elif m and not call and not ln.rstrip().endswith(','):
                    n = m.group(1)
                    rec(a)['defs'].append('%s:%d as %s' % (f, i + 1, n))
                    names.setdefault(n, set()).add(a)
                    local[(f, n)] = a
                elif call or m:
                    rec(a)['sites'].append(site(f, lines, i, window))
                else:
                    rec(a)['mentions'].append('%s:%d' % (f, i + 1))
    if names:
        pat = re.compile(r'\b(%s)\b' % '|'.join(map(re.escape, names)))
        for f, lines in files.items():
            if not is_code(f):
                continue
            for i, ln in enumerate(lines):
                if ADDR.search(ln) or IGNORE.match(ln):
                    continue
                for n in dict.fromkeys(pat.findall(ln)):
                    a = local.get((f, n))
                    if a is None and n.isupper() and len(names[n]) == 1:
                        a = next(iter(names[n]))
                    if a and '(' in ln:
                        agents[a]['sites'].append(site(f, lines, i, window))
                    elif a:
                        agents[a]['refs'].append('%s:%d' % (f, i + 1))
    return agents


def load_book(path):
    try:
        with open(path, encoding='utf-8') as fh:
            data = json.load(fh)
    except OSError:
        raise Problem('agents file not found or unreadable: %s' % path)
    except ValueError as e:
        raise Problem('agents file is not valid JSON: %s (%s)' % (path, e))
    book = {}

    def visit(x, key=''):
        if isinstance(x, dict):
            hits = [(k, v.strip()) for k, v in x.items() if isinstance(v, str) and ADDR.fullmatch(v.strip())]
            get = lambda ks: next((x[k] for k in ks if isinstance(x.get(k), str) and x[k]), '')
            for k, v in hits:
                book.setdefault(v, (get(NAMES) or key or k, get(SELLERS)) if len(hits) == 1 else (k, ''))
            for k, v in x.items():
                visit(v, str(k))
        elif isinstance(x, list):
            for v in x:
                visit(v, key)
    visit(data)
    return book


def render(root, agents, book, src, window):
    nm = lambda a: book.get(a, ('unknown agent', ''))
    out = [MARK, '', '# Dependencies: external agents this code calls', '',
           'Static scan of `%s` on %s. No agent was called, so nothing here says which agents are online.'
           % (os.path.basename(os.path.abspath(root)), time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())),
           'Names and sellers: %s.' % ('from `%s`' % os.path.basename(src) if src else 'none supplied, so agents show as unknown'),
           'Guard check: words within %d lines of each call site (except/catch, fallback, replay, timeout, retry). '
           'A word match, not proof that the handler covers the call.' % window, '']
    if not agents:
        out += ['No agent1q... address found in the scanned files.', '']
    for a in sorted(agents, key=lambda x: (nm(x)[0], x)):
        r, (name, seller) = agents[a], nm(a)
        out += ['## %s%s' % (name, ' (seller: %s)' % seller if seller else ''), '',
                '- Address: `%s`%s' % (a, '' if len(a) == 65 else ' WARNING: %d characters, expected 65; possible cut-off copy' % len(a))]
        if r['defs']:
            out.append('- Defined: ' + '; '.join(r['defs']))
        todo, texts = [], []
        for s in r['sites']:
            w = '%s:%d' % (s['file'], s['line'])
            out.append('- Call site `%s`: %s (%s)%s' % (w, s['status'].upper(), ', '.join(s['signals']) or 'no guard word within %d lines' % window,
                                                        ' text near handler: `%s`' % s['text'] if s['text'] else ''))
            if s['status'] == 'guarded' and s['text']:
                texts.append('`%s` (%s)' % (s['text'], w))
            else:
                todo.append(w)
        if r['refs']:
            out.append('- Other references, no call on the line: ' + ', '.join(r['refs']))
        if r['mentions']:
            out.append('- Mentions in docs or data: ' + ', '.join(r['mentions']))
        if not r['sites']:
            off = '[TODO: no call site traced; the address may be reached through a dict, attribute, config or env var]'
        elif todo:
            off = '[TODO: read %s and say what the user sees]' % ', '.join(todo)
        else:
            off = 'text found near the handler: %s (script evidence; confirm by reading)' % '; '.join(texts)
        out += ['- If offline: ' + off, '']
    gone = sorted(v[0] or k for k, v in book.items() if k not in agents)
    if gone:
        out += ['## In the agents file but not found in the scanned files', ''] + ['- ' + g for g in gone] + ['']
    return '\n'.join(out)


def summary(agents):
    c = {'guarded': 0, 'partial': 0, 'bare': 0}
    for r in agents.values():
        for s in r['sites']:
            c[s['status']] += 1
    return 'STILL STANDING: %d agents | %d call sites | guarded %d | partial %d | bare %d | untraced %d' % (
        len(agents), sum(c.values()), c['guarded'], c['partial'], c['bare'], sum(1 for r in agents.values() if not r['sites']))


def run(repo, book_file=None, out='DEPENDENCIES.md', window=8, force=False, quiet=False):
    if not os.path.isdir(repo):
        raise Problem('not a folder: %s' % repo)
    if not 1 <= window <= 200:
        raise Problem('--window must be between 1 and 200')
    auto = os.path.join(repo, 'agents.json')
    src = book_file or (auto if os.path.isfile(auto) else None)
    book = load_book(src) if src else {}
    agents = scan(repo, window, [p for p in (src, out, __file__) if p])
    if os.path.isfile(out) and not force:
        with open(out, encoding='utf-8', errors='replace') as fh:
            if MARK not in fh.read(400):
                raise Problem('%s exists and was not written by this script; use --out or --force' % out)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as fh:
        fh.write(render(repo, agents, book, src, window) + '\n')
    if not quiet:
        print(summary(agents) + ' | wrote ' + out)
    return agents


def selftest():
    A = ['agent1q' + c * 58 for c in 'acdef']
    short = 'agent1q' + 'z' * 30
    with tempfile.TemporaryDirectory() as t:
        def put(name, text):
            p = os.path.join(t, name)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'w', encoding='utf-8') as fh:
                fh.write(text)
        gap = '\n' * 20
        put('agents.py', 'WEATHER = %r\nROAMIE = %r\n' % (A[0], A[1]))
        put('app.py', 'from agents import WEATHER, ROAMIE\ndef a(q):\n    return ask(WEATHER, q)\n' + gap
            + 'def b(q):\n    try:\n        return ask(ROAMIE, q, timeout=20)\n    except Exception:\n        return %r\n' % 'Plan unavailable right now'
            + gap + 'def c(q):\n    return ask(%r, q, timeout=5)\n' % A[2])
        put('README.md', 'Weather: %s\nOld: %s\n' % (A[0], short))
        put('node_modules/x.js', 'send(%r)\n' % A[3])
        put('mine.md', 'hand-written\n')
        put('agents.json', json.dumps([{'name': 'Current Weather Data', 'seller': 'dbakhru', 'address': A[0]},
                                       {'name': 'Ghost', 'seller': 'x', 'address': A[4]}]))
        out = os.path.join(t, 'docs', 'DEPENDENCIES.md')
        ag = run(t, None, out, quiet=True)
        with open(out, encoding='utf-8') as fh:
            md = fh.read()

        def refused(*args):
            try:
                run(t, *args, quiet=True)
            except Problem:
                return True
            return False
        st = lambda a: [s['status'] for s in ag[a]['sites']]
        checks = [('vendor folder skipped', len(ag) == 4 and A[3] not in ag),
                  ('constant traced to a bare call, import ignored', st(A[0]) == ['bare']),
                  ('handler nearby is guarded', st(A[1]) == ['guarded']),
                  ('handler text captured', ag[A[1]]['sites'][0]['text'] == 'Plan unavailable right now'),
                  ('timeout without handler is partial', st(A[2]) == ['partial']),
                  ('doc mention is not a call site', ag[A[0]]['mentions'] == ['README.md:1']),
                  ('name and seller from agents.json', '## Current Weather Data (seller: dbakhru)' in md),
                  ('cut-off address flagged', 'possible cut-off' in md),
                  ('unused agent listed, no-call notice printed', '- Ghost' in md and 'No agent was called' in md),
                  ('summary counts', summary(ag).endswith('guarded 1 | partial 1 | bare 1 | untraced 1')),
                  ('missing agents file refused', refused(os.path.join(t, 'nope.json'), out)),
                  ('foreign file not overwritten', refused(None, os.path.join(t, 'mine.md')))]
    bad = [n for n, ok in checks if not ok]
    for n in bad:
        print('FAIL: ' + n)
    print('selftest %d/%d' % (len(checks) - len(bad), len(checks)))
    return 1 if bad else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description='Static scan for agent1q... dependencies. Never calls an agent.')
    ap.add_argument('repo', nargs='?', default='.')
    ap.add_argument('--agents', help='JSON with name, seller and address per agent (default: agents.json in the repo)')
    ap.add_argument('--out', default='DEPENDENCIES.md')
    ap.add_argument('--window', type=int, default=8, help='lines either side of a call site to search (default 8)')
    ap.add_argument('--force', action='store_true', help='overwrite a file this script did not write')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    run(a.repo, a.agents, a.out, a.window, a.force)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError) as e:
        print('still_standing: %s' % e, file=sys.stderr)
        sys.exit(2)
