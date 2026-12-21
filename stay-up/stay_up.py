#!/usr/bin/env python3
# stay_up.py: restart a command (your local agent) each time it exits.
# Standard library only, no network, installs nothing. Author: AVemmos
# Usage: python3 stay_up.py [options] -- python my_agent.py
import argparse, json, os, signal, subprocess, sys, tempfile, time

HOUR = 3600.0
FLAKY = '''import os, sys
p = sys.argv[1]
n = int(open(p).read()) if os.path.exists(p) else 0
open(p, 'w').write(str(n + 1))
print('boom', n, flush=True)
sys.exit(0 if n >= int(sys.argv[2]) else 3)
'''


def stamp():
    return time.strftime('%Y-%m-%d %H:%M:%S')


def verdict(d, t):
    if d.get('state') == 'stopped':
        return 'STOPPED'
    if t - d['epoch'] > 3 * float(d.get('beat', 5)) + 1:
        return 'STALE'
    return 'UP' if d.get('state') == 'running' else 'RESTARTING'


class Sup:
    def __init__(self, cmd, o):
        self.cmd, self.o, self.child = cmd, o, None
        self.starts, self.restarts, self.last_exit = 0, [], None

    def log(self, msg):
        line = '%s [%s] %s' % (stamp(), self.o.name, msg)
        with open(self.o.log, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
        if not self.o.quiet:
            try:
                print(line, flush=True)
            except OSError:
                pass

    def beat(self, state):
        t, c, o = time.time(), self.child, self.o
        self.restarts = [r for r in self.restarts if t - r < o.window]
        d = {'name': o.name, 'state': state, 'time': stamp(), 'epoch': t, 'beat': o.beat,
             'supervisor_pid': os.getpid(),
             'child_pid': c.pid if c is not None and c.poll() is None else None,
             'starts': self.starts, 'restarts_last_hour': len(self.restarts),
             'last_exit': self.last_exit}
        try:
            with open(o.heartbeat + '.tmp', 'w', encoding='utf-8') as f:
                json.dump(d, f)
            os.replace(o.heartbeat + '.tmp', o.heartbeat)
        except OSError:
            pass

    def nap(self, seconds, state):
        end = time.time() + seconds
        while True:
            self.beat(state)
            left = end - time.time()
            if left <= 0:
                return
            time.sleep(min(left, self.o.beat))

    def stop_child(self, first=2.0, grace=5.0):
        c = self.child
        if c is None or c.poll() is not None:
            return
        try:
            try:
                c.wait(timeout=first)  # Ctrl-C reaches the child too; let it finish
            except subprocess.TimeoutExpired:
                c.terminate()
                try:
                    c.wait(timeout=grace)
                except subprocess.TimeoutExpired:
                    c.kill()
                    c.wait()
        except (OSError, KeyboardInterrupt):
            try:
                c.kill()
            except OSError:
                pass

    def run(self):
        o, backoff = self.o, self.o.backoff_min
        out = open(o.child_log, 'ab') if o.child_log else None
        env = dict(os.environ, PYTHONUNBUFFERED='1')
        try:
            while True:
                t0 = time.time()
                try:
                    self.child = subprocess.Popen(
                        self.cmd, cwd=o.cwd, env=env, stdout=out,
                        stderr=subprocess.STDOUT if out else None)
                except OSError as e:
                    self.log('cannot start the command: %s' % e)
                    self.beat('stopped')
                    return 2
                self.starts += 1
                self.log('start #%d pid %d' % (self.starts, self.child.pid))
                while True:
                    self.beat('running')
                    try:
                        code = self.child.wait(timeout=o.beat)
                        break
                    except subprocess.TimeoutExpired:
                        pass
                ran = time.time() - t0
                self.last_exit = code
                self.log('exit code %s after %.1fs' % (code, ran))
                if code == 0 and o.stop_on_zero:
                    self.log('clean exit, not restarting (--stop-on-zero)')
                    self.beat('stopped')
                    return 0
                if ran >= o.ok_after:
                    backoff = o.backoff_min
                self.beat('backoff')
                if o.max_restarts and len(self.restarts) >= o.max_restarts:
                    wait = max(self.restarts[0] + o.window - time.time(), 0)
                    self.log('restart cap: %d reached, pausing %.0fs' % (o.max_restarts, wait))
                    self.nap(wait, 'paused')
                self.log('restart in %.1fs' % backoff)
                self.nap(backoff, 'backoff')
                self.restarts.append(time.time())
                backoff = min(backoff * 2, o.backoff_max)
        except KeyboardInterrupt:
            self.stop_child()
            self.log('stopped by Ctrl-C or signal')
            self.beat('stopped')
            return 0
        finally:
            if out:
                out.close()


def status(path):
    try:
        with open(path, encoding='utf-8') as f:
            d = json.load(f)
        t = time.time()
        v = verdict(d, t)
        print('STAY UP STATUS: %s | state %s | heartbeat %.0fs old | starts %s | '
              'restarts last hour %s | last exit %s'
              % (v, d.get('state'), t - d['epoch'], d.get('starts'),
                 d.get('restarts_last_hour'), d.get('last_exit')))
        return 0 if v == 'UP' else 1
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        print('STAY UP STATUS: NO HEARTBEAT | cannot read %s' % path)
        return 1


def parser():
    p = argparse.ArgumentParser(description='Restart a command each time it exits.',
                                usage='python3 stay_up.py [options] -- <command>')
    p.add_argument('--name', default='stay_up')
    p.add_argument('--log', default='stay_up.log')
    p.add_argument('--heartbeat', default='stay_up.heartbeat.json')
    p.add_argument('--child-log', help='append the command output to this file')
    p.add_argument('--cwd', help='folder the command runs in')
    p.add_argument('--max-restarts', type=int, default=20, help='per hour, 0 = no cap')
    p.add_argument('--backoff-min', type=float, default=1.0)
    p.add_argument('--backoff-max', type=float, default=60.0)
    p.add_argument('--ok-after', type=float, default=30.0, help='a run this long resets the wait')
    p.add_argument('--beat', type=float, default=5.0, help='seconds between heartbeats')
    p.add_argument('--stop-on-zero', action='store_true')
    p.add_argument('--status', action='store_true')
    p.add_argument('--selftest', action='store_true')
    return p


def selftest():
    res = []

    def check(label, ok):
        res.append(bool(ok))
        print('%s %s' % ('ok  ' if ok else 'FAIL', label))

    def read(p):
        with open(p, encoding='utf-8') as f:
            return f.read()

    with tempfile.TemporaryDirectory() as d:
        j = lambda n: os.path.join(d, n)

        def opts(**kw):
            o = parser().parse_args([])
            o.log, o.heartbeat, o.window, o.quiet = j('t.log'), j('t.hb.json'), HOUR, True
            o.beat, o.backoff_min, o.backoff_max = 0.05, 0.1, 0.4
            for k, v in kw.items():
                setattr(o, k, v)
            return o

        py, flaky, cnt = sys.executable, j('flaky.py'), j('count')
        with open(flaky, 'w', encoding='utf-8') as f:
            f.write(FLAKY)
        o = opts(stop_on_zero=True, child_log=j('child.log'))
        rc = Sup([py, flaky, cnt, '2'], o).run()
        log = read(o.log)
        hb = json.loads(read(o.heartbeat))
        check('crashing child is restarted until it exits clean',
              rc == 0 and log.count('] start #') == 3)
        check('exit codes are logged', log.count('exit code 3') == 2 and 'exit code 0' in log)
        check('backoff doubles (0.1s then 0.2s)',
              'restart in 0.1s' in log and 'restart in 0.2s' in log)
        check('child output lands in --child-log', read(o.child_log).count('boom') == 3)
        check('heartbeat holds state, starts and last exit',
              hb['state'] == 'stopped' and hb['starts'] == 3 and hb['last_exit'] == 0)
        check('command line is not written to log or heartbeat',
              'flaky' not in log and 'flaky' not in json.dumps(hb))
        os.remove(cnt)
        o = opts(stop_on_zero=True, max_restarts=1, window=2.0, log=j('cap.log'))
        rc = Sup([py, flaky, cnt, '2'], o).run()
        log = read(o.log)
        check('restart cap pauses, then carries on',
              rc == 0 and 'restart cap' in log and log.count('] start #') == 3)
        o = opts(log=j('miss.log'))
        rc = Sup([j('no-such-program')], o).run()
        check('missing command stops with code 2 and a log line',
              rc == 2 and 'cannot start' in read(o.log))
        s = Sup([], opts())
        s.child = subprocess.Popen([py, '-c', 'import time; time.sleep(60)'])
        t = time.time()
        s.stop_child(first=0.1, grace=3)
        check('stop ends a running child', s.child.poll() is not None and time.time() - t < 6)
        hbd = {'state': 'running', 'epoch': t, 'beat': 5}
        check('status: fresh heartbeat + running = UP', verdict(hbd, t + 2) == 'UP')
        check('status: old heartbeat = STALE', verdict(hbd, t + 60) == 'STALE')
        check('status: backoff = RESTARTING, stopped = STOPPED',
              verdict(dict(hbd, state='backoff'), t + 1) == 'RESTARTING'
              and verdict(dict(hbd, state='stopped'), t + 999) == 'STOPPED')
    print('SELFTEST: %d/%d passed' % (sum(res), len(res)))
    return 0 if all(res) else 1


def main():
    argv, cmd = sys.argv[1:], []
    if '--' in argv:
        i = argv.index('--')
        argv, cmd = argv[:i], argv[i + 1:]
    p = parser()
    o = p.parse_args(argv)
    o.window, o.quiet, o.beat = HOUR, False, max(o.beat, 0.05)
    if o.selftest:
        return selftest()
    if o.status:
        return status(o.heartbeat)
    if not cmd:
        p.error('no command given. Example: python3 stay_up.py -- python my_agent.py')

    def term(sig, frame):
        raise KeyboardInterrupt

    for s in ('SIGTERM', 'SIGHUP'):
        n = getattr(signal, s, None)
        if n is not None and signal.getsignal(n) != signal.SIG_IGN:
            signal.signal(n, term)
    return Sup(cmd, o).run()


if __name__ == '__main__':
    sys.exit(main())
