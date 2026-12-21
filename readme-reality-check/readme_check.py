#!/usr/bin/env python3
"""README Reality Check: does the repo hold what the README names?
Offline, standard library. Runs no command, opens no .env file. Author: AVemmos"""
import json, os, re, shlex, sys, tempfile
from urllib.parse import unquote

SKIP = {'.git', 'node_modules', 'venv', '.venv', 'env', '__pycache__', 'dist', 'build', '.tox'}
SAFE = ('example', 'sample', 'template')
DOCS = ('.md', '.rst', '.txt')
PLAIN = ('Dockerfile', 'Makefile', 'Procfile', 'LICENSE')
SYS = {'PATH', 'HOME', 'PWD', 'USER', 'SHELL'}
ENVL = ('env', 'dotenv', 'ini')
SHELL = ('', 'bash', 'sh', 'shell', 'zsh', 'console', 'terminal', 'bat', 'cmd', 'powershell') + ENVL
KNOWN = set('python python3 py pip pip3 uv poetry node npm npx yarn pnpm bun bash sh source cd cp mv git '
            'docker uvicorn gunicorn streamlit flask pytest chmod cat'.split())
EXT = re.compile(r'\.(py|js|ts|tsx|jsx|json|ya?ml|toml|md|txt|sh|html|css|cfg|ini|env|example|lock|ipynb|csv|sql|bat|ps1|svg|png|jpe?g|gif|pdf)$', re.I)
NOTFILE = re.compile(r'(?i)(node|next|vue|three|express|react|nuxt|d3)\.js$')
ENV = re.compile(r'[A-Z][A-Z0-9]*_[A-Z0-9_]+$')
ASSIGN = re.compile(r'^\s*(?:\$ )?(?:export |set )?([A-Z][A-Z0-9_]{2,})=')
USE = re.compile(r'\$\{?([A-Z][A-Z0-9_]{2,})')
AGENT = re.compile(r'agent1q[0-9a-z]{6,}')
LINK = re.compile(r'\]\(\s*<?([^)\s>]+)|(?:src|href)=["\']([^"\']+)')
PRE = r'^(\w+=\S*\s+)+'


def looks(t):
    return (bool(t) and not re.search(r'[\s<>{}*$|=()\[\],;:@"\']', t) and t[0] != '-'
            and not NOTFILE.match(t) and ('/' in t or bool(EXT.search(t)) or t in PLAIN))


def scan(readme, root):
    root, rd = os.path.abspath(root), os.path.abspath(readme)
    index, names, out, seen, skipped, clone = [], {}, [], set(), [0], [False]
    for d, ds, fs in os.walk(root):
        ds[:] = sorted(x for x in ds if x not in SKIP)
        for f in sorted(fs):
            p = os.path.join(d, f)
            rel = os.path.relpath(p, root).replace(os.sep, '/')
            names.setdefault(f, rel)
            if p == rd or (f.startswith('.env') and not f.endswith(SAFE)):
                continue
            try:
                if os.path.getsize(p) <= 1 << 20:
                    with open(p, encoding='utf-8') as h:
                        index.append((rel, h.read().splitlines()))
            except (OSError, UnicodeDecodeError):
                pass

    def add(status, kind, ln, text, note):
        if (kind, text, note) not in seen:
            seen.add((kind, text, note))
            out.append((status, kind, ln, text, note))

    def ref(kind, ln, name, extra=''):
        pat = re.compile(r'(?<![A-Za-z0-9_])%s(?![A-Za-z0-9_])' % re.escape(name))
        loc = None
        for rel, lines in index:
            n = next((i for i, l in enumerate(lines, 1) if pat.search(l)), 0)
            if n and not rel.lower().endswith(DOCS):
                loc = '%s:%d' % (rel, n)
                break
            if n and not loc:
                loc = '%s:%d (docs only)' % (rel, n)
        add('FOUND' if loc else 'MISSING', kind, ln, name, (loc or 'in no other repo file') + extra)

    def look(tok, cwd, strict):
        t = tok.rstrip('/')
        if not t or tok[0] in '~/':
            return 'NOT CHECKED', 'absolute or home path'
        if os.path.basename(t) == '.env':
            return 'NOT CHECKED', '.env is local and never opened'
        p = os.path.normpath(os.path.join(cwd, t))
        rel = os.path.relpath(p, root).replace(os.sep, '/')
        if rel.startswith('..'):
            return 'NOT CHECKED', 'outside the repo'
        if rel.split('/')[0] in SKIP:
            return 'NOT CHECKED', 'generated or local folder'
        if os.path.exists(p):
            return 'FOUND', rel
        alt = names.get(os.path.basename(t))
        if not strict and '/' not in t and alt:
            return 'FOUND', 'at ' + alt
        if not strict and '/' in t and not EXT.search(t) and not os.path.isdir(os.path.join(root, t.split('/')[0])):
            return 'NOT CHECKED', 'first folder not in repo, may not be a path'
        return 'MISSING', 'not at ' + rel + (', but there is ' + alt if alt else '')

    def command(raw, ln, st):
        line = re.sub(PRE, '', raw.split(' #')[0].strip().rstrip('\\').replace('\\', '/').strip())
        try:
            toks = shlex.split(line)
        except ValueError:
            toks = line.split()
        if not toks:
            return
        c, cwd, hit = toks[0], st['cwd'], []

        def put(s, n):
            hit.append(1)
            add(s, 'command', ln, line, n)

        def has(f):
            return os.path.exists(os.path.join(cwd, f + '.py')) or os.path.isdir(os.path.join(cwd, f))

        if c == 'git' and 'clone' in toks:
            clone[0] = True
        if c == 'cd' and len(toks) > 1:
            s, n = look(toks[1], cwd, True)
            if s == 'FOUND':
                st['cwd'] = os.path.join(cwd, toks[1])
            elif s == 'MISSING' and (clone[0] or toks[1].strip('/') == os.path.basename(root)):
                s, n = 'NOT CHECKED', 'the repo folder itself'
            return put(s, toks[1] + ': ' + n)
        args = toks if '/' in c else toks[1:]
        if c in ('touch', 'mkdir', 'echo', 'rm', 'curl', 'wget'):
            args = []
        for i, a in enumerate(args):
            if a.startswith('>'):
                args = args[:i]
                break
        args = [a for a in args if looks(a)]
        if c in ('cp', 'mv'):
            args = args[:1]
        if c.startswith('py') and '-m' in toks[:-1]:
            m = toks[toks.index('-m') + 1].replace('.', '/')
            if m.split('/')[0] not in SKIP and has(m):
                put('FOUND', 'module ' + m)
        if {'uvicorn', 'gunicorn', 'hypercorn'} & set(toks):
            for a in toks:
                m = re.match(r'([\w.]+):[A-Za-z_]\w*$', a)
                if m:
                    f = m.group(1).replace('.', '/')
                    put('FOUND' if has(f) else 'MISSING', a + ': module ' + f)
        if c in ('npm', 'yarn', 'pnpm', 'bun') and toks[1:2] == ['run'] and len(toks) > 2:
            try:
                with open(os.path.join(cwd, 'package.json'), encoding='utf-8') as h:
                    ok = toks[2] in json.load(h).get('scripts', {})
            except (OSError, ValueError, AttributeError):
                ok = False
            put('FOUND' if ok else 'MISSING', 'package.json script ' + toks[2])
        for a in args:
            s, n = look(a, cwd, True)
            put(s, a + ': ' + n)
        if not hit:
            add('NOT CHECKED', 'command', ln, line, 'nothing local to check; never run')

    with open(rd, encoding='utf-8', errors='replace') as h:
        lines = h.read().splitlines()
    fence, lang, st = False, '', {'cwd': root}
    for ln, l in enumerate(lines, 1):
        for a in AGENT.findall(l):
            ref('agent', ln, a, '' if len(a) == 65 else ' [length %d, a full address is 65]' % len(a))
        m = re.match(r'\s*(```|~~~)\s*([\w+-]*)', l)
        if m:
            fence, lang, st = not fence, m.group(2).lower(), {'cwd': root}
            continue
        if fence:
            if lang not in SHELL:
                continue
            for rx in (ASSIGN, USE):
                for n in rx.findall(l):
                    if n not in SYS:
                        ref('env', ln, n)
            body = l.strip()
            dollar = body.startswith('$ ')
            body = body[2:] if dollar else body
            first = re.sub(PRE, '', body).split(' ')[0]
            if lang not in ENVL and body[:1] not in ('', '#') and (dollar or first in KNOWN or first.startswith('./')):
                for part in re.split(r'&&|;', body):
                    command(part, ln, st)
            continue
        for t in re.findall(r'`([^`\n]+)`', l):
            t = t.strip()
            u = t.replace('\\', '/')
            if ENV.match(t):
                ref('env', ln, t)
            elif ' ' in t and t.split()[0] in KNOWN:
                for part in re.split(r'&&|;', t):
                    command(part, ln, {'cwd': root})
            elif looks(u):
                s, n = look(u, root, False)
                add(s, 'path', ln, t, n)
        for m in LINK.finditer(l):
            t = m.group(1) or m.group(2)
            if re.match(r'[A-Za-z][\w+.-]*:|#|//', t):
                skipped[0] += 1
                continue
            t = unquote(t.split('#')[0].split('?')[0]).lstrip('/')
            if t:
                s, n = look(t, root, True)
                add(s, 'link', ln, t, n)
    return out, skipped[0]


def selftest():
    a, b = 'agent1q' + 'x' * 58, 'agent1qyyyyyyyy'
    files = {
        'agent.py': 'import os\nSEED = os.environ["AGENT_SEED"]\nME = "%s"\n' % a,
        'src/util.py': '', '.env.example': 'API_KEY=\n', '.env': 'ONLY_IN_ENV=1\n',
        'package.json': '{"scripts": {"dev": "x"}}', 'docs/guide.md': 'x\n',
        'README.md': 'Run `agent.py`, `util.py`, `gone.py`. Set `API_KEY`, `ONLY_IN_ENV`.\n'
                     '[b](docs/nope.md) [s](https://example.com) `fetchai/uAgents`\n' + a + ' ' + b + '\n'
                     '```bash\ngit clone https://example.com/x.git\ncd x\ncp .env.example .env\n'
                     'python util.py\nnpm run build\nuvicorn agent:app\n```\n'}
    want = [('path', 'agent.py', 'FOUND'), ('path', 'util.py', 'FOUND'), ('path', 'gone.py', 'MISSING'),
            ('env', 'API_KEY', 'FOUND'), ('env', 'ONLY_IN_ENV', 'MISSING'), ('link', 'docs/nope.md', 'MISSING'),
            ('path', 'fetchai/uAgents', 'NOT CHECKED'), ('agent', a, 'FOUND'), ('agent', b, 'MISSING'),
            ('command', 'cd x', 'NOT CHECKED'), ('command', 'cp .env.example .env', 'FOUND'),
            ('command', 'python util.py', 'MISSING'), ('command', 'npm run build', 'MISSING'),
            ('command', 'uvicorn agent:app', 'FOUND')]
    with tempfile.TemporaryDirectory() as d:
        for rel, text in files.items():
            p = os.path.join(d, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'w', encoding='utf-8') as h:
                h.write(text)
        items, skipped = scan(os.path.join(d, 'README.md'), d)
    got = {(i[1], i[3]): i[0] for i in items}
    ok = sum(got.get((k, t)) == s for k, t, s in want) + (skipped == 1)
    print('SELFTEST: %d/%d passed' % (ok, len(want) + 1))
    return 0 if ok == len(want) + 1 else 1


def main(argv):
    if '--selftest' in argv:
        return selftest()
    pos = [a for a in argv if not a.startswith('--')]
    cand = pos[:1] or [f for f in ('README.md', 'readme.md', 'Readme.md', 'README.rst', 'README.txt', 'README') if os.path.isfile(f)]
    if not cand or not os.path.isfile(cand[0]):
        print('RESULT: README REALITY CHECK | no README file found')
        return 2
    items, skipped = scan(cand[0], os.path.dirname(os.path.abspath(cand[0])))
    order = ('MISSING', 'NOT CHECKED', 'FOUND')
    items.sort(key=lambda i: (order.index(i[0]), i[2]))
    c = lambda k, v: sum(1 for i in items if i[k] == v)
    result = ('RESULT: README REALITY CHECK | found %d | missing %d | not checked %d | paths %d | command checks %d '
              '| env %d | links %d | agents %d | urls and anchors skipped %d') % (
        c(0, 'FOUND'), c(0, 'MISSING'), c(0, 'NOT CHECKED'), c(1, 'path'), c(1, 'command'),
        c(1, 'env'), c(1, 'link'), c(1, 'agent'), skipped)
    if '--json' in argv:
        keys = ('status', 'kind', 'line', 'text', 'note')
        print(json.dumps({'result': result, 'items': [dict(zip(keys, i)) for i in items]}, indent=1))
    else:
        for s, k, ln, t, n in items:
            print('%-11s %-7s %s:%d  %s  [%s]' % (s, k, os.path.basename(cand[0]), ln, t, n))
        print(result)
    return 1 if c(0, 'MISSING') else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
