#!/usr/bin/env python3
"""Repo Snow Report: read-only repo counts read out as a ski-resort morning report.
Standard library only, no network. Author: AVemmos"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

SKIP = {".git", "node_modules", "venv", ".venv", "dist", "build", "__pycache__", "target", "vendor"}
MARK = re.compile(r"\b(TODO|FIXME)\b")
MAX_READ = 1000000
INF = float("inf")
POWDER = [(0, "groomed corduroy, no new snow"), (5, "a light dusting"),
          (20, "boot-deep and squeaky"), (INF, "a powder day, deep and fluffy")]
VIS = [(0, "bluebird, clear to the horizon"), (9, "a few flurries of plans"),
       (49, "steady snowfall of plans"), (INF, "a full blizzard of plans, plenty to ski tomorrow")]


def git(path, *args):
    try:
        r = subprocess.run(["git", "-C", path] + list(args), capture_output=True,
                           encoding="utf-8", errors="replace", timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


def walk(path):
    found = []
    for root, dirs, names in os.walk(path):
        dirs[:] = [x for x in dirs if x not in SKIP and not x.startswith(".")]
        found += [os.path.relpath(os.path.join(root, n), path) for n in names]
    return found


def files(path):
    out = git(path, "ls-files", "-z")
    if out is None:
        return walk(path)
    return [f for f in out.split("\0") if f and not set(f.split("/")) & SKIP]


def scan(path, names):
    todos, big, big_size = 0, None, -1
    for rel in sorted(names):
        full = os.path.join(path, rel)
        if os.path.islink(full) or not os.path.isfile(full):
            continue
        try:
            size = os.path.getsize(full)
            if size > big_size:
                big, big_size = rel, size
            if size > MAX_READ:
                continue
            with open(full, "rb") as fh:
                data = fh.read()
        except OSError:
            continue
        if b"\0" in data:
            continue
        todos += sum(1 for line in data.decode("utf-8", "replace").splitlines() if MARK.search(line))
    return todos, big, max(big_size, 0)


def gather(path, hours=24):
    def count(*args):
        try:
            return int(git(path, *args).strip())
        except (AttributeError, ValueError):
            return 0
    fresh = total = lifts = None
    if git(path, "rev-parse", "--is-inside-work-tree") is not None:
        total = count("rev-list", "--count", "HEAD")
        fresh = count("rev-list", "--count", "--since=%d.hours.ago" % hours, "HEAD")
        lifts = len((git(path, "for-each-ref", "--format=%(refname)", "refs/heads") or "").split())
    todos, big, big_size = scan(path, files(path))
    return {"fresh": fresh, "hours": hours, "total": total, "todos": todos,
            "lifts": lifts, "big": big, "big_size": big_size}


def size_text(n):
    if n < 1024:
        return "%d B" % n
    for unit in ("KB", "MB"):
        n /= 1024.0
        if n < 1024:
            return "%.1f %s" % (n, unit)
    return "%.1f GB" % (n / 1024.0)


def pick(n, steps):
    for limit, text in steps:
        if n <= limit:
            return text


def plural(n, word):
    return "%d %s" % (n, word if n == 1 else word + ("es" if word.endswith("ch") else "s"))


def report(d, resort):
    out = ["SNOW REPORT for %s (1 cm = 1 commit)" % resort]
    if d["fresh"] is None:
        out += ["Fresh powder: gauge not installed  [no git data]",
                "Base depth: unmeasured  [no git data]"]
    else:
        out.append("Fresh powder: %d cm, %s  [%s in the last %d h]" % (
            d["fresh"], pick(d["fresh"], POWDER), plural(d["fresh"], "commit"), d["hours"]))
        out.append("Base depth: %d cm, %s  [%s in total]" % (
            d["total"], "packed and holding" if d["total"] else "first flakes still to fall",
            plural(d["total"], "commit")))
    out.append("Visibility: %s  [%s]" % (pick(d["todos"], VIS), plural(d["todos"], "TODO/FIXME line")))
    n = d["lifts"]
    if n is None:
        out.append("Lifts running: lift map not posted  [no git data]")
    else:
        chairs = "%d chairs spinning" % n if n > 1 else "the main chair is spinning" if n else "lifts warming up"
        out.append("Lifts running: %s  [%s]" % (chairs, plural(n, "local branch")))
    if d["big"] is None:
        out.append("Cornice watch: none today  [no files found]")
    else:
        name = d["big"] if len(d["big"]) <= 40 else "..." + d["big"][-37:]
        out.append("Cornice watch: %s is the grandest drift on the ridge  [largest file, %s]" % (
            name, size_text(d["big_size"])))
    return out


def oneline(d, resort):
    if d["fresh"] is None:
        snow = "no git data"
    else:
        snow = "%s of fresh powder in %d h, base %d, %s running" % (
            plural(d["fresh"], "commit"), d["hours"], d["total"], plural(d["lifts"], "lift"))
    big = "none" if d["big"] is None else "%s (%s)" % (os.path.basename(d["big"]), size_text(d["big_size"]))
    return "Snow report for %s: %s, %s, cornice %s." % (
        resort, snow, plural(d["todos"], "TODO/FIXME line"), big)


def selftest():
    tmp = tempfile.mkdtemp(prefix="snowreport_")

    def put(rel, data):
        full = os.path.join(tmp, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "wb") as fh:
            fh.write(data)
    put("src/a.py", b"# TODO one\nx = 1\n# FIXME two\nTODOS_DONE = 3\n")
    put("big.bin", b"\0TODO\n" * 500)
    put("node_modules/x.js", b"// TODO skipped\n")
    names = walk(tmp)
    todos, big, size = scan(tmp, names)
    shutil.rmtree(tmp, ignore_errors=True)
    full = {"fresh": 12, "hours": 24, "total": 240, "todos": 7, "lifts": 1,
            "big": "big.bin", "big_size": 2048}
    rep = report(full, "Test Peak")
    bare = report(dict(full, fresh=None, total=None, lifts=None), "Test Peak")
    checks = [
        ("counts TODO and FIXME lines, whole words only", todos == 2),
        ("largest file found", big == "big.bin" and size == 3000),
        ("vendor folder skipped", not any("node_modules" in n for n in names)),
        ("sizes read well", size_text(2048) == "2.0 KB" and size_text(500) == "500 B"),
        ("powder wording steps", pick(0, POWDER).startswith("groomed") and pick(21, POWDER).startswith("a powder day")),
        ("header plus five lines", len(rep) == 6),
        ("real numbers beside the lines", "[12 commits in the last 24 h]" in rep[1] and "[1 local branch]" in rep[4]),
        ("no git: says so, invents nothing", "no git data" in bare[1] and "no git data" in bare[4]),
    ]
    ok = 0
    for name, good in checks:
        ok += bool(good)
        print(("ok   " if good else "FAIL ") + name)
    print("%d/%d" % (ok, len(checks)))
    return 0 if ok == len(checks) else 1


def main():
    ap = argparse.ArgumentParser(description="Read-only repo snow report.")
    ap.add_argument("path", nargs="?", default=".")
    ap.add_argument("--resort", help="header name (default: folder name)")
    ap.add_argument("--hours", type=int, default=24)
    ap.add_argument("--oneline", action="store_true")
    ap.add_argument("--markdown", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    path = os.path.abspath(a.path)
    if not os.path.isdir(path):
        print("Not a folder: %s" % a.path)
        return 2
    d = gather(path, max(1, a.hours))
    resort = a.resort or os.path.basename(path) or "this repo"
    if a.json:
        text = json.dumps(d, indent=1)
    elif a.oneline:
        text = oneline(d, resort)
    else:
        text = "\n".join(report(d, resort))
    if a.markdown:
        text = "```\n" + text + "\n```"
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
