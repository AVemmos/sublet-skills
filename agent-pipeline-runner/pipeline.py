#!/usr/bin/env python3
"""Agent Pipeline Runner. Author: AVemmos. Standard library only.

  python pipeline.py selftest
  python pipeline.py check steps.json [--var key=value]
  python pipeline.py run steps.json --call module:function [--out DIR]
                     [--var key=value] [--inline]

Call function: fn(address, prompt) or fn(address, prompt, timeout=seconds),
sync or async, returning a str, a dict with "text" or an object with .text.
"""
import argparse, asyncio, importlib, inspect, json, os, re, sys
import tempfile, threading, time

REF = re.compile(r"[{][{] *([A-Za-z0-9_-]+)(?::([0-9]+))? *[}][}]")
ID = re.compile(r"[A-Za-z0-9_-]+")
PLACEHOLDER = re.compile(r"PASTE|YOUR_|[<> ]|[.][.][.]")
EMPTY = "empty reply (return a str, a dict with 'text' or an object with .text)"
DONE = ("live", "own", "replayed")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def check(spec, extra=()):
    """List of problems; empty means runnable. Calls nothing."""
    steps = spec.get("steps") if isinstance(spec, dict) else None
    if not isinstance(steps, list) or not steps:
        return ["'steps' must be a non-empty list"]
    errs, var = [], spec.get("vars", {})
    if not isinstance(var, dict):
        errs.append("'vars' must be an object of name: value pairs")
        var = {}
    known = set(var) | set(extra)
    for n, s in enumerate(steps, 1):
        if not isinstance(s, dict):
            errs.append("step %d: must be an object" % n)
            continue
        sid = s.get("id")
        tag = "step %d (%s): " % (n, s.get("id", "no id"))
        ok = isinstance(sid, str) and bool(ID.fullmatch(sid))
        if not ok or sid in known:
            errs.append(tag + "'id' must be text (letters, digits, _ or -), unique and not a variable name")
        agent, call, prompt = s.get("agent", ""), s.get("call", ""), s.get("prompt")
        if not agent and not call:
            errs.append(tag + "needs 'agent' (address) or 'call' (module:function)")
        if agent and (not isinstance(agent, str) or PLACEHOLDER.search(agent)):
            errs.append(tag + "agent address looks like an unfilled placeholder")
        if call and (not isinstance(call, str) or ":" not in call):
            errs.append(tag + "'call' must be module:function")
        if not isinstance(prompt, str) or not prompt.strip():
            errs.append(tag + "'prompt' must be non-empty text")
        else:
            for name, _ in REF.findall(prompt):
                if name not in known:
                    errs.append(tag + "{{%s}} is not a variable (--var %s=...) or an earlier step" % (name, name))
        t, g = s.get("timeout", 60), s.get("grace", 0)
        if not num(t) or t <= 0 or not num(g) or g < 0:
            errs.append(tag + "'timeout' must be a positive number, 'grace' zero or more (seconds)")
        if s.get("on_fail", "stop") not in ("stop", "continue"):
            errs.append(tag + "'on_fail' must be 'stop' or 'continue'")
        if ok:
            known.add(sid)
    return errs


def fill(template, values):
    """One pass only, so braces inside an agent's reply are never expanded."""
    def sub(m):
        text = values[m.group(1)]
        return text[:int(m.group(2))] if m.group(2) else text
    return REF.sub(sub, template)


def resolve(target):
    mod, _, name = target.partition(":")
    if os.getcwd() not in sys.path:
        sys.path.insert(0, os.getcwd())
    return getattr(importlib.import_module(mod), name)


def unpack(res):
    """(text, replayed, label) from whatever the call function returned."""
    if res is None:
        return "", False, ""
    if isinstance(res, str):
        return res, False, ""
    get = res.get if isinstance(res, dict) else (lambda k: getattr(res, k, None))
    return str(get("text") or ""), bool(get("replayed")), str(get("label") or "")


def takes_timeout(fn):
    try:
        ps = inspect.signature(fn).parameters.values()
        return any(p.name == "timeout" or p.kind == p.VAR_KEYWORD for p in ps)
    except (TypeError, ValueError):
        return False


def invoke(fn, address, prompt, timeout):
    res = fn(address, prompt, timeout=timeout) if takes_timeout(fn) else fn(address, prompt)
    return asyncio.run(res) if inspect.iscoroutine(res) else res


def timed(fn, address, prompt, timeout, grace, inline):
    """Wait timeout + grace, so a function that hits its own timeout can still
    hand back its replay or error. Returns (box, seconds)."""
    if grace is None:
        grace = max(5, timeout / 4) if takes_timeout(fn) else 0
    box, t0 = {}, time.time()

    def work():
        try:
            box["res"] = invoke(fn, address, prompt, timeout)
        except Exception as e:  # a failed step is reported, never a crash
            box["err"] = "%s: %s" % (type(e).__name__, e)

    if inline:
        work()
    else:
        th = threading.Thread(target=work, daemon=True)
        th.start()
        th.join(timeout + grace)
        if th.is_alive():
            msg = "timeout after %gs (timeout %g + grace %g)" % (timeout + grace, timeout, grace)
            return {"err": msg}, round(time.time() - t0, 2)
    return box, round(time.time() - t0, 2)


def run(spec, default_fn, out_dir=".", extra=None, inline=False, log=print):
    extra = extra or {}
    errs = check(spec, extra)
    if errs:
        raise ValueError("; ".join(errs))
    values = {k: str(v) for k, v in dict(spec.get("vars", {}), **extra).items()}
    started, rows, stopped = time.strftime("%Y-%m-%d %H:%M:%S"), [], False
    for s in spec["steps"]:
        row = {"id": s["id"], "name": s.get("name", s["id"]), "seller": s.get("seller", ""),
               "agent": s.get("agent", ""), "prompt": "", "output": "", "seconds": 0,
               "status": "skipped", "note": "an earlier step failed"}
        rows.append(row)
        values[s["id"]] = ""
        if not stopped:
            row["prompt"] = fill(s["prompt"], values)
            try:
                fn = resolve(s["call"]) if s.get("call") else default_fn
            except Exception as e:
                box = {"err": "could not load %s: %s" % (s.get("call"), e)}
            else:
                box, row["seconds"] = timed(fn, row["agent"], row["prompt"],
                                            s.get("timeout", 60), s.get("grace"), inline)
            text, replayed, label = unpack(box.get("res"))
            if "err" in box or not text.strip():
                row["status"], row["note"] = "failed", box.get("err") or EMPTY
                values[s["id"]] = str(s.get("fallback", ""))
                stopped = s.get("on_fail", "stop") == "stop"
                if not stopped and values[s["id"]]:
                    row["note"] += "; later steps received this step's fallback text"
            else:
                row["status"] = "replayed" if replayed else ("live" if row["agent"] else "own")
                row["output"], row["note"] = text, label
                values[s["id"]] = text
        log("%-12s %-9s %7.2fs  %s" % (row["id"], row["status"], row["seconds"], row["note"]))
    write(spec.get("name", "pipeline"), started, rows, out_dir)
    return rows


def write(name, started, rows, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    counts = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    doc = {"pipeline": name, "started": started, "counts": counts, "steps": rows}
    with open(os.path.join(out_dir, "transcript.json"), "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
    tally = ", ".join("%d %s" % (v, k) for k, v in sorted(counts.items()))
    md = ["# %s: run transcript" % name, "", "Started %s. Steps: %s." % (started, tally), ""]
    for n, r in enumerate(rows, 1):
        who = " (%s)" % r["seller"] if r["seller"] else ""
        md += ["## %d. %s%s: %s" % (n, r["name"], who, r["status"].upper()), "",
               "- agent: %s" % (r["agent"] or "none, own step"),
               "- seconds: %s" % r["seconds"]]
        if r["note"]:
            md.append("- note: %s" % r["note"])
        for title, key in (("Input", "prompt"), ("Output", "output")):
            if r[key]:
                md += ["", title + ":", "", "~~~~", r[key], "~~~~"]
        md.append("")
    with open(os.path.join(out_dir, "transcript.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))


def selftest():
    def fake(address, prompt, timeout=5):
        if address == "slow":
            time.sleep(1.5)
        if address == "boom":
            raise RuntimeError("agent offline")
        if address == "saved":  # waits out its own timeout, then replays
            time.sleep(timeout + 0.2)
            return {"text": "old reply", "replayed": True, "label": "[replayed]"}
        return {"text": "[%s] got: %s" % (address, prompt)}

    def step(i, agent, prompt, **kw):
        return dict(id=i, agent=agent, prompt=prompt, **kw)

    spec = {"vars": {"place": "Truckee"}, "steps": [
        step("a", "one", "Weather in {{place}}?"),
        step("b", "boom", "Use {{a}}", on_fail="continue", fallback="no data"),
        step("c", "slow", "x", timeout=0.2, grace=0.1, on_fail="continue"),
        step("d", "two", "a={{a:9}} b={{b}} c={{c}} raw={{ a }}"),
        step("e", "saved", "z", timeout=0.2),
        step("f", "boom", "y"),
        step("g", "one", "never sent")]}
    bad = {"vars": None, "steps": [step(1, "PASTE_ADDRESS", "{{later}}")]}
    assert len(check(bad)) == 4, check(bad)
    with tempfile.TemporaryDirectory() as d:
        rows = run(spec, fake, d, log=lambda line: None)
        got = [r["status"] for r in rows]
        want = ["live", "failed", "failed", "live", "replayed", "failed", "skipped"]
        assert got == want, got
        assert "timeout" in rows[2]["note"], rows[2]
        want = "a=[one] got b=no data c= raw=[one] got: Weather in Truckee?"
        assert rows[3]["prompt"] == want, rows[3]["prompt"]
        counts = load(os.path.join(d, "transcript.json"))["counts"]
        assert counts == {"live": 2, "failed": 3, "replayed": 1, "skipped": 1}, counts
        assert os.path.getsize(os.path.join(d, "transcript.md")) > 0
    print("selftest OK (offline, fake agents): templating, fallback, timeout, grace, stop-on-fail, transcripts")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description="Run a fixed chain of agent calls from a steps file.")
    p.add_argument("cmd", choices=["selftest", "check", "run"])
    p.add_argument("steps", nargs="?")
    p.add_argument("--call", help="module:function for steps without their own 'call'")
    p.add_argument("--out", default=".")
    p.add_argument("--var", action="append", default=[], metavar="key=value")
    p.add_argument("--inline", action="store_true", help="no worker thread; your function enforces its own timeout")
    a = p.parse_args(argv)
    if a.cmd == "selftest":
        return selftest()
    if not a.steps or any("=" not in v for v in a.var):
        p.error("give a steps file; --var needs key=value")
    extra, fn, spec = dict(v.split("=", 1) for v in a.var), None, None
    try:
        spec = load(a.steps)
        errs = check(spec, extra)
    except (OSError, ValueError) as e:  # missing file or invalid JSON
        errs = ["cannot read %s: %s" % (a.steps, e)]
    if a.cmd == "run" and not errs:
        if a.call:
            try:
                fn = resolve(a.call)
            except Exception as e:
                errs.append("cannot load --call %s: %s: %s" % (a.call, type(e).__name__, e))
        elif any(not s.get("call") for s in spec["steps"]):
            errs.append("pass --call module:function (some steps have no 'call' of their own)")
        try:
            os.makedirs(a.out, exist_ok=True)
        except OSError as e:
            errs.append("cannot create --out %s: %s" % (a.out, e))
    for e in errs:
        print("PROBLEM:", e)
    if errs:
        return 2
    if a.cmd == "check":
        print("OK: %d steps checked, nothing was called" % len(spec["steps"]))
        return 0
    rows = run(spec, fn, a.out, extra, a.inline)
    print("Wrote transcript.json and transcript.md in", os.path.abspath(a.out))
    return 0 if all(r["status"] in DONE for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
