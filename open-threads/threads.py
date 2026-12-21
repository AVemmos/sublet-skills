#!/usr/bin/env python3
# Open Threads: TODO/FIXME lines and README limit bullets, with file and line.
# Read-only, standard library, no network. Author: AVemmos
import argparse, json, os, re, shlex, shutil, subprocess, sys, tempfile

TAG = re.compile(r'\b(TODO|FIXME)\b')
HEAD = re.compile(r'^(#{1,6})\s+(.*)')
SECT = re.compile(r'limit|known (issue|bug|problem)|caveat|roadmap|next steps?|future|\bto-?do\b'
                  r'|not (yet|done|working)|unfinished|what.s (missing|left)', re.I)
BULLET = re.compile(r'^\s*(?:[-*+]|\d+[.)])\s+(.*)')
REF = re.compile(r'`([^`]+):(\d+)`')
LONG = re.compile(r'[A-Za-z0-9_-]{32,}')
SKIP_DIRS = {'node_modules', 'venv', 'env', 'dist', 'build', '__pycache__', 'site-packages', 'target'}


def clean(s):
    return LONG.sub('[masked]', ' '.join(s.split()))[:200]


def list_files(root, use_git):
    if use_git:
        try:
            r = subprocess.run(['git', '-C', root, 'ls-files', '-z'], capture_output=True, timeout=30)
            if r.returncode == 0:
                return sorted(f for f in r.stdout.decode('utf-8', 'replace').split('\0') if f), 'git'
        except (OSError, subprocess.SubprocessError):
            pass
    out = []
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x[0] != '.' and x not in SKIP_DIRS]
        out += [os.path.relpath(os.path.join(d, f), root).replace(os.sep, '/') for f in files if f[0] != '.']
    return sorted(out), 'walk'


def scan(root, use_git=True, skip=()):
    files, source = list_files(root, use_git)
    me = os.path.realpath(__file__)
    home = os.path.dirname(me)
    own = os.path.exists(os.path.join(home, 'SKILL.md'))
    skip = {os.path.realpath(p) for p in skip} | {me}
    threads, scanned, skipped = {}, 0, 0
    for rel in files:
        path = os.path.join(root, rel)
        base = os.path.basename(rel)
        rp = os.path.realpath(path)
        if base == 'ISSUES.md' or rp in skip or (own and rp.startswith(home + os.sep)):
            continue
        try:
            if os.path.getsize(path) > 1000000:
                raise OSError
            with open(path, 'rb') as f:
                raw = f.read()
        except OSError:
            skipped += 1
            continue
        if b'\0' in raw:
            skipped += 1
            continue
        scanned += 1
        readme = base.lower().startswith('readme')
        level, sect, fence = 0, '', False
        for n, line in enumerate(raw.decode('utf-8', 'replace').splitlines(), 1):
            if readme:
                if line.lstrip().startswith('```'):
                    fence = not fence
                h = None if fence else HEAD.match(line)
                if h:
                    lv = len(h.group(1))
                    if SECT.search(h.group(2)):
                        level, sect = lv, clean(h.group(2))
                    elif level and lv <= level:
                        level = 0
                    continue
                b = BULLET.match(line) if level and not fence else None
                if b and not re.match(r'\[[xX]\]', b.group(1)):
                    threads[(rel, n)] = {'file': rel, 'line': n, 'kind': 'README', 'section': sect, 'text': clean(b.group(1))}
                    continue
            m = TAG.search(line)
            if m:
                threads[(rel, n)] = {'file': rel, 'line': n, 'kind': m.group(1), 'text': clean(line)}
    return threads, {'files': scanned, 'skipped': skipped, 'source': source}


def count_line(threads, st):
    k = [t['kind'] for t in threads.values()]
    return 'OPEN THREADS: todo %d | fixme %d | readme bullets %d | files scanned %d | skipped %d | source %s' % (
        k.count('TODO'), k.count('FIXME'), k.count('README'), st['files'], st['skipped'], st['source'])


def check(path, threads):
    with open(path, encoding='utf-8', errors='replace') as f:
        text = f.read()
    seen, unknown, misq = set(), [], []
    for ln in text.splitlines():
        m = REF.search(ln)
        if not m:
            continue
        key = (m.group(1), int(m.group(2)))
        if key not in threads:
            unknown.append('%s:%d' % key)
            continue
        seen.add(key)
        q = re.search(r'"(.*)"', ln[m.end():])
        if q and ' '.join(q.group(1).split()) not in threads[key]['text']:
            misq.append('%s:%d' % key)
    left = sorted(k for k in threads if k not in seen)
    line = 'ISSUES CHECK: issues %d | threads %d | cited %d | not cited %d | unknown refs %d | misquoted %d | unclear %d' % (
        len(re.findall(r'(?m)^## (.+)$', text)), len(threads), len(seen), len(left), len(unknown), len(misq), text.count('[TODO:'))
    return line, left, unknown, misq


def gh_commands(path):
    with open(path, encoding='utf-8', errors='replace') as f:
        parts = re.split(r'(?m)^## (.+)$', f.read())[1:]
    cmds = []
    for title, body in zip(parts[0::2], parts[1::2]):
        title = re.sub(r'^\d+[.)]\s*', '', title.strip())
        cmds.append('gh issue create --title %s --body %s' % (shlex.quote(title), shlex.quote(body.split('\n---')[0].strip())))
    return cmds


def selftest():
    d = tempfile.mkdtemp()

    def w(name, data):
        p = os.path.join(d, name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'wb') as f:
            f.write(data.encode())
    w('app.py', 'x = 1  # TODO: retry on timeout\n# mastodon TODOS\n# FIXME key ' + 'a' * 40 + '\n')
    w('README.md', '# P\n## Known issues\n- No retry\n- [x] done\n```\n# TODO in fence\n```\n### Sub\n* Slow start\n## Usage\n- not a limit\n')
    w('sub/b.bin', '\0TODO')
    w('node_modules/x.js', '// TODO vendor\n')
    w('ISSUES.md', '## 1. Retry\n- `app.py:1` TODO: "retry on timeout"\n- `README.md:3` "No retries"\n- `gone.py:9` "x"\nNext step: [TODO: ask owner]\n\n---\nfooter\n')
    iss = os.path.join(d, 'ISSUES.md')
    t, st = scan(d, False)
    line, left, unknown, misq = check(iss, t)
    cmds = gh_commands(iss)
    shutil.rmtree(d, ignore_errors=True)
    tests = [
        ('TODO with file and line', t.get(('app.py', 1), {}).get('kind') == 'TODO'),
        ('whole word only', ('app.py', 2) not in t),
        ('FIXME found, long token masked', t.get(('app.py', 3), {}).get('text') == '# FIXME key [masked]'),
        ('README bullet under a limits heading', t.get(('README.md', 3), {}).get('section') == 'Known issues'),
        ('ticked box skipped', ('README.md', 4) not in t),
        ('TODO in a README code fence is not a heading', t.get(('README.md', 6), {}).get('kind') == 'TODO'),
        ('sub-heading stays, next heading ends the section', ('README.md', 9) in t and ('README.md', 11) not in t),
        ('binary, vendor folder and ISSUES.md left out', st['skipped'] == 1 and len(t) == 5),
        ('count line', count_line(t, st) == 'OPEN THREADS: todo 2 | fixme 1 | readme bullets 2 | files scanned 2 | skipped 1 | source walk'),
        ('check line', line == 'ISSUES CHECK: issues 1 | threads 5 | cited 2 | not cited 3 | unknown refs 1 | misquoted 1 | unclear 1'),
        ('check lists', unknown == ['gone.py:9'] and misq == ['README.md:3'] and len(left) == 3),
        ('gh command printed, footer dropped', len(cmds) == 1 and cmds[0].startswith('gh issue create --title Retry --body ') and 'footer' not in cmds[0]),
    ]
    bad = [n for n, ok in tests if not ok]
    for n in bad:
        print('FAIL  ' + n)
    print('SELFTEST: %d/%d passed' % (len(tests) - len(bad), len(tests)))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description='List TODO/FIXME lines and README limit bullets with file and line. Read-only.')
    ap.add_argument('root', nargs='?', default='.')
    ap.add_argument('--all', action='store_true', help='walk the folder instead of asking git (includes untracked files)')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--check', metavar='ISSUES.md', help='verify refs and quotes in an issues file')
    ap.add_argument('--gh', metavar='ISSUES.md', help='print gh issue create commands (never runs them)')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(errors='replace')
    if a.selftest:
        return selftest()
    try:
        if a.gh:
            for c in gh_commands(a.gh):
                print(c + '\n')
            print('# printed only; nothing was run')
            return 0
        threads, st = scan(a.root, not a.all, [a.check] if a.check else [])
        if a.check:
            line, left, unknown, misq = check(a.check, threads)
            for label, items in (('NOT CITED', ['%s:%d' % k for k in left]), ('UNKNOWN REF', unknown), ('MISQUOTED', misq)):
                for i in items:
                    print('%s  %s' % (label, i))
            print(count_line(threads, st))
            print(line)
            return 1 if left or unknown or misq else 0
    except OSError as e:
        print('cannot read: %s' % (e.strerror or 'file error'))
        return 2
    rows = [threads[k] for k in sorted(threads)]
    if a.json:
        print(json.dumps({'threads': rows, 'count': count_line(threads, st)}, indent=1))
    else:
        for t in rows:
            sec = ' [%s]' % t['section'] if t.get('section') else ''
            print('%s:%d  %s%s  %s' % (t['file'], t['line'], t['kind'], sec, t['text']))
        print(count_line(threads, st))
    return 0


if __name__ == '__main__':
    sys.exit(main())
