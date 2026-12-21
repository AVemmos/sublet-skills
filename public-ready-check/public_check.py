#!/usr/bin/env python3
# Public-Ready Check: offline scan of a repo and its git history for secret shapes.
# Standard library only, no network, read-only. Pattern matching, not a guarantee.
# Usage: public_check.py [repo] [--max-mb=10] [--no-history]   or   --selftest
# Author: AVemmos
import os
import re
import subprocess
import sys

KEYS = [(k, re.compile(r)) for k, r in [
    ('private-key-block', '-----BEGIN [A-Z ]*PRIVATE KEY-----'),
    ('github-token', r'\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_\w{22,})'),
    ('aws-access-key', r'\bAKIA[0-9A-Z]{16}\b'),
    ('jwt', r'\beyJ[\w-]{10,}[.]eyJ[\w-]{10,}[.][\w-]{10,}'),
    ('sk-key', r'\bsk-[\w-]{20,}'),
    ('hex64', r'\b[0-9a-fA-F]{64}\b'),
]]
ASSIGN = re.compile(
    r'(?i)(\w{0,40}(?:seed(?:_?phrase)?|mnemonic|secret|passw(?:or)?d|(?:api|access|private|secret)_?key|token))'
    r'''["']?\s*[:=]\s*["']([^"'\s][^"']{7,})["']''')
SEEDY = re.compile('seed|mnemonic|private')
PLACEHOLDER = re.compile('(?i)your|xxx|example|change.?me|placeholder|dummy|todo|<|[$][{]|[{][{]|[.]{3}')
HUNK = re.compile('@@ -[0-9]+(?:,[0-9]+)? [+]([0-9]+)')
SKIP_END = ('.lock', 'package-lock.json', 'pnpm-lock.yaml', '.min.js', '.map')
SKIP_DIRS = {'.git', 'node_modules', 'venv', '.venv', '__pycache__', 'dist', 'build'}
MARK = chr(1)


def is_env(path):
    b = os.path.basename(path).lower()
    hit = b == '.env' or b.startswith('.env.') or b.endswith('.env')
    return hit and not re.search('example|sample|template', b)


def mask(s):
    if s.startswith('-----'):
        return s
    if len(s) < 16:
        return '%s*** (%d chars)' % (s[:2], len(s))
    return '%s***%s (%d chars)' % (s[:4], s[-2:], len(s))


def scan_text(line):
    line, out = line[:4000], []
    for kind, rx in KEYS:
        for m in rx.finditer(line):
            out.append(('REVIEW' if kind == 'hex64' else 'KEY', kind, m.group(0)))
    for m in ASSIGN.finditer(line):
        name, val = m.group(1).lower(), m.group(2)
        seedy = bool(SEEDY.search(name))
        dup = [o for o in out if o[2] in val or val in o[2]]
        if dup and not (seedy and dup[0][1] == 'hex64'):
            continue
        if PLACEHOLDER.search(val):
            out.append(('SKIP', name, val))
            continue
        for o in dup:
            out.remove(o)
        out.append(('SEED' if seedy else 'REVIEW', name + ' assignment', val))
    return out


def new_state():
    return {'found': {}, 'skipped': 0, 'env_hist': {}}


def add(st, hits, where, in_tree):
    for lv, kind, val in hits:
        if lv == 'SKIP':
            st['skipped'] += in_tree
            continue
        f = st['found'].setdefault((lv, kind, val), {'files': [], 'commits': []})
        f['files' if in_tree else 'commits'].append(where)


def scan_history(lines, st):
    commit, path, n, commits = '', None, 0, 0
    for raw in lines:
        line = raw.rstrip()
        if line.startswith(MARK):
            commit, path, commits = line[1:], None, commits + 1
        elif line.startswith('+++ '):
            path = line[6:] if line.startswith('+++ b/') else None
            if path and is_env(path):
                st['env_hist'][path] = commit
        elif line.startswith('@@ '):
            m = HUNK.match(line)
            n = int(m.group(1)) if m else 0
        elif line.startswith('+'):
            if path and not path.lower().endswith(SKIP_END):
                add(st, scan_text(line[1:]), '%s %s:%d' % (commit, path, n), False)
            n += 1
        elif line[:1] in ('', ' '):
            n += 1
    return commits


def list_files(root):
    try:
        out = subprocess.run(['git', '-C', root, 'ls-files', '-z'], capture_output=True, check=True).stdout
        return [p for p in out.decode('utf-8', 'replace').split(chr(0)) if p], True
    except Exception:
        files = []
        for d, dirs, names in os.walk(root):
            dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
            files += [os.path.relpath(os.path.join(d, x), root) for x in names]
        return files, False


def brief(items):
    more = ' (+%d more)' % (len(items) - 3) if len(items) > 3 else ''
    return ', '.join(items[:3]) + more


def main(argv):
    if '--selftest' in argv:
        return selftest()
    paths = [a for a in argv if not a.startswith('--')]
    root, max_mb = (paths[0] if paths else '.'), 10.0
    for a in argv:
        if a.startswith('--max-mb='):
            max_mb = float(a.split('=', 1)[1])
    if not os.path.isdir(root):
        print('ERROR: not a folder: ' + root)
        return 2
    st, big, envs = new_state(), [], []
    files, is_git = list_files(root)
    for p in files:
        full = os.path.join(root, p)
        try:
            size = os.path.getsize(full)
            if size > max_mb * 1e6:
                big.append('%s (%.1f MB)' % (p, size / 1e6))
            if is_env(p):
                envs.append(p)
            if size > 2e6 or p.lower().endswith(SKIP_END):
                continue
            with open(full, 'rb') as fh:
                data = fh.read()
        except OSError:
            continue
        if bytes(1) in data[:2000]:
            continue
        for i, line in enumerate(data.decode('utf-8', 'replace').splitlines(), 1):
            add(st, scan_text(line), '%s:%d' % (p, i), True)
    scanned, commits = is_git and '--no-history' not in argv, 0
    if scanned:
        cmd = ['git', '-C', root, 'log', '-p', '--all', '--no-color', '--no-ext-diff',
               '--src-prefix=a/', '--dst-prefix=b/', '--format=%x01%h']
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                encoding='utf-8', errors='replace')
        commits = scan_history(proc.stdout, st)
        proc.wait()
    order = ['KEY', 'SEED', 'REVIEW']
    count, hist_only = dict.fromkeys(order, 0), 0
    for (lv, kind, val), f in sorted(st['found'].items(), key=lambda kv: order.index(kv[0][0])):
        count[lv] += 1
        gone = not f['files']
        hist_only += gone
        print('[%s] %s  %s%s' % (lv, kind, mask(val), '  HISTORY ONLY: gone from files, still in commits' if gone else ''))
        if f['files']:
            print('      files:   ' + brief(f['files']))
        if f['commits']:
            print('      commits: ' + brief(f['commits']))
    for p in sorted(set(envs)):
        print('[ENV] %s is %s' % (p, 'tracked by git' if is_git else 'in the folder'))
    old = sorted(p for p in st['env_hist'] if p not in envs)
    for p in old:
        print('[ENV] %s  HISTORY ONLY: committed in %s' % (p, st['env_hist'][p]))
    for b in big:
        print('[BIG] ' + b)
    if not is_git:
        print('[NOTE] not a git repo (or git is missing): history not scanned')
    elif subprocess.run(['git', '-C', root, 'check-ignore', '-q', '--no-index', '.env'],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode != 0:
        print('[NOTE] .gitignore does not cover .env')
    n_env = len(set(envs)) + len(old)
    print('RESULT: PUBLIC-READY CHECK | keys %d | seeds %d | review %d | history-only %d | .env files %d'
          ' | large files %d | files %d | history %s | placeholders skipped %d'
          % (count['KEY'], count['SEED'], count['REVIEW'], hist_only, n_env, len(big), len(files),
             '%d commits' % commits if scanned else 'not scanned', st['skipped']))
    print('Pattern matching only: a clean result is not a guarantee.')
    return 1 if count['KEY'] + count['SEED'] + n_env else 0


def selftest():
    a = 'a1Zq' * 12
    k = lambda s: [h[:2] for h in scan_text(s)]
    st = new_state()
    log = [MARK + 'abc1234', '+++ b/agent.py', '@@ -0,0 +5,2 @@', '+import os',
           '+seed = "winter hack agent phrase"', MARK + 'def5678', '+++ b/.env', '@@ -0,0 +1 @@', '+X=1']
    n = scan_history(log, st)
    hit = st['found'].get(('SEED', 'seed assignment', 'winter hack agent phrase'), {})
    m = mask('sk-' + a)
    checks = [
        k('c = Client("' + 'sk-' + a + '")') == [('KEY', 'sk-key')],
        k('t = "' + 'gh' + 'p_' + a[:36] + '"') == [('KEY', 'github-token')],
        k('id: ' + 'AK' + 'IA' + 'ABCDEFGHIJKLMNOP') == [('KEY', 'aws-access-key')],
        k('ey' + 'J' + a[:12] + '.' + 'ey' + 'J' + a[:12] + '.' + a[:12]) == [('KEY', 'jwt')],
        k('Agent(name="a", seed="winter hack agent phrase")') == [('SEED', 'seed assignment')],
        k('PRIVATE_KEY = "' + 'ab12' * 16 + '"') == [('SEED', 'private_key assignment')],
        k('sha = ' + 'ab12' * 16) == [('REVIEW', 'hex64')],
        k('seed = os.getenv("AGENT_SEED")') == [],
        k('api_key = "your-api-key-here"') == [('SKIP', 'api_key')],
        m.startswith('sk-a') and a not in m and m.endswith('(51 chars)'),
        is_env('.env') and is_env('api/.env.local') and not is_env('.env.example') and not is_env('environment.py'),
        n == 2 and hit.get('commits') == ['abc1234 agent.py:6'] and st['env_hist'] == {'.env': 'def5678'},
    ]
    ok = sum(bool(c) for c in checks)
    print('selftest: %d/%d' % (ok, len(checks)))
    return 0 if ok == len(checks) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
