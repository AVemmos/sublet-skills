#!/usr/bin/env python3
# Demo Safety Net: save every live agent reply; when a call times out, fails or
# comes back empty, return the last saved reply, flagged as replayed.
# Standard library only. Author: AVemmos
import argparse, asyncio, hashlib, importlib, json, os, sys, tempfile, threading, time

CACHE = os.environ.get('SAFETY_NET_FILE', 'demo_cache.json')
_lock = threading.Lock()


def _key(address, prompt):
    norm = ' '.join(str(prompt).split()).lower()
    return hashlib.sha256((address + '|' + norm).encode()).hexdigest()[:16]


def _load(path):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except ValueError:
        os.replace(path, path + '.bad')  # keep the unreadable file, start clean
        return {}


def save(address, prompt, text, origin='call', path=None):
    path = path or CACHE
    with _lock:
        data = _load(path)
        data[_key(address, prompt)] = {
            'address': address, 'prompt': prompt, 'text': text, 'origin': origin,
            'ts': time.time(), 'at': time.strftime('%Y-%m-%d %H:%M')}
        with open(path + '.tmp', 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=1, ensure_ascii=False)
        os.replace(path + '.tmp', path)


def lookup(address, prompt, loose=False, path=None):
    data = _load(path or CACHE)
    hit = data.get(_key(address, prompt))
    if hit:
        return hit, 'exact'
    same = [e for e in data.values() if e['address'] == address] if loose else []
    return (max(same, key=lambda e: e['ts']), 'same-agent') if same else (None, None)


def _text(reply):
    if isinstance(reply, dict) and 'text' in reply:
        reply = reply['text']
    elif hasattr(reply, 'text') and not isinstance(reply, (dict, list, tuple)):
        reply = reply.text
    if reply is None:
        return ''
    return reply if isinstance(reply, str) else json.dumps(reply, default=str, ensure_ascii=False)


def _result(address, prompt, text, why, started, loose, path):
    out = {'text': text, 'replayed': False, 'source': 'live', 'label': '',
           'seconds': round(time.time() - started, 2)}
    if text.strip():
        return out
    hit, match = lookup(address, prompt, loose, path)
    out['why'] = why
    if not hit:
        out.update(source='none', label='[no live reply: %s; nothing recorded]' % why)
        return out
    note = ' (pasted by hand)' if hit['origin'] == 'manual' else ''
    note += ' (for a different prompt)' if match == 'same-agent' else ''
    out.update(text=hit['text'], replayed=True, source='replay', match=match, recorded_at=hit['at'],
               label='[replayed: reply saved %s%s; live call %s]' % (hit['at'], note, why))
    return out


def guarded(call_fn, address, prompt, timeout=20, loose=False, path=None, extract=_text):
    started, box = time.time(), {}
    if os.environ.get('SAFETY_NET_MODE') == 'replay':
        return _result(address, prompt, '', 'skipped (replay mode)', started, loose, path)

    def work():
        try:
            box['text'] = extract(call_fn(address, prompt))
            if box['text'].strip():
                save(address, prompt, box['text'], path=path)  # late replies are saved too
        except Exception as e:
            box['err'] = '%s: %s' % (type(e).__name__, e)

    if timeout is None:
        work()
    else:
        t = threading.Thread(target=work, daemon=True)
        t.start()
        t.join(timeout)
    if 'text' in box:
        why = 'returned empty'
    elif 'err' in box:
        why = 'failed (%s)' % box['err']
    else:
        why = 'timed out after %ss' % timeout
    return _result(address, prompt, box.get('text', ''), why, started, loose, path)


async def aguarded(call_fn, address, prompt, timeout=20, loose=False, path=None, extract=_text):
    started, text = time.time(), ''
    if os.environ.get('SAFETY_NET_MODE') == 'replay':
        why = 'skipped (replay mode)'
    else:
        try:
            text = extract(await asyncio.wait_for(call_fn(address, prompt), timeout))
            why = 'returned empty'
            if text.strip():
                save(address, prompt, text, path=path)
        except asyncio.TimeoutError:
            why = 'timed out after %ss' % timeout
        except Exception as e:
            why = 'failed (%s: %s)' % (type(e).__name__, e)
    return _result(address, prompt, text, why, started, loose, path)


def _selftest():
    os.environ.pop('SAFETY_NET_MODE', None)
    path = os.path.join(tempfile.mkdtemp(), 'cache.json')
    calls = []

    def fake(address, prompt):
        calls.append(prompt)
        if len(calls) > 1:
            time.sleep(3)  # every call after the first hangs
        return {'text': 'hello from ' + address}

    a = guarded(fake, 'agent1qtest', 'Hi  there', timeout=1, path=path)
    b = guarded(fake, 'agent1qtest', 'hi there', timeout=1, path=path)
    c = guarded(fake, 'agent1qtest', 'another prompt', timeout=1, path=path)
    ok = [a['source'], b['source'], c['source']] == ['live', 'replay', 'none'] and b['text'] == a['text']
    print(b['label'])
    print(c['label'])
    print('PASS' if ok else 'FAIL: %s' % [a, b, c])
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description='Demo Safety Net')
    sub = ap.add_subparsers(dest='cmd', required=True)
    rec = sub.add_parser('record', help='call agents now and save their replies')
    rec.add_argument('--call', required=True, help='module:function taking (address, prompt)')
    rec.add_argument('--plan', help='JSON file: list of {address, prompt}')
    rec.add_argument('--timeout', type=float, default=60)
    rec.add_argument('pair', nargs='*', help='ADDRESS PROMPT')
    put = sub.add_parser('put', help='save a reply you really received (file or stdin)')
    put.add_argument('address')
    put.add_argument('prompt')
    put.add_argument('--file')
    sub.add_parser('list', help='show recordings and their age')
    sub.add_parser('selftest', help='offline check, about 2 seconds')
    a = ap.parse_args()
    if a.cmd == 'selftest':
        return _selftest()
    if a.cmd == 'list':
        rows = sorted(_load(CACHE).values(), key=lambda e: e['ts'])
        for e in rows:
            print('%4d min old | %-6s | %s | %r | %d chars' % (
                (time.time() - e['ts']) / 60, e['origin'], e['address'][:16], e['prompt'][:40], len(e['text'])))
        if not rows:
            print('nothing recorded yet in ' + CACHE)
        return 0
    if a.cmd == 'put':
        text = (open(a.file, encoding='utf-8').read() if a.file else sys.stdin.read()).strip()
        if not text:
            print('empty reply, nothing saved')
            return 2
        save(a.address, a.prompt, text, origin='manual')
        print('saved (marked as pasted by hand)')
        return 0
    sys.path.insert(0, os.getcwd())
    mod, _, name = a.call.partition(':')
    fn = getattr(importlib.import_module(mod), name)
    call = (lambda ad, pr: asyncio.run(fn(ad, pr))) if asyncio.iscoroutinefunction(fn) else fn
    pairs = [(x['address'], x['prompt']) for x in json.load(open(a.plan, encoding='utf-8'))] if a.plan else []
    if len(a.pair) == 2:
        pairs.append(tuple(a.pair))
    if not pairs:
        print('nothing to record: give ADDRESS PROMPT or --plan file.json')
        return 2
    missed = 0
    for ad, pr in pairs:
        r = guarded(call, ad, pr, timeout=a.timeout)
        missed += r['source'] != 'live'
        status = {'live': 'RECORDED', 'replay': 'KEPT OLD', 'none': 'MISSING'}[r['source']]
        print('%-8s | %s | %r | %ss %s' % (status, ad[:16], pr[:40], r['seconds'], r.get('why', '')))
    return 1 if missed else 0


if __name__ == '__main__':
    sys.exit(main())
