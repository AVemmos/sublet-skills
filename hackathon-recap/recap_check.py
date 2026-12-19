#!/usr/bin/env python3
"""recap_check.py: word counts, unsourced numbers, claim words, seller thank-yous
and TODO markers for a recap draft. Standard library only, no network. It only
reads files and, with --git, runs a read-only git log. Author: AVemmos"""
import argparse
import re
import subprocess
import sys

LIMITS = {"post": 120, "blog": 400}
CLAIMS = ["users", "customers", "revenue", "won", "winner", "winning", "prize",
          "award", "first place", "finalist", "funding", "investors", "viral",
          "downloads", "signups", "sign-ups", "paying", "waitlist", "dozens",
          "hundreds", "thousands", "millions"]
DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")
TODO = re.compile(r"\[TODO[^\]]*\]")


def numbers(text, parts=False):
    found = set(DATE.findall(text))
    if parts:  # a source date also vouches for its year and day of month
        for d in list(found):
            found.update((d[:4], str(int(d[8:]))))
    for m in NUM.findall(DATE.sub(" ", text)):
        found.add(m.replace(",", ""))
    return found


def has(text, word):
    pat = r"(?<![\w'\u2019])%s(?!\w|['\u2019]\w)" % re.escape(word)
    return re.search(pat, text) is not None


def words(text):
    return sum(1 for t in TODO.sub(" ", text).split() if re.search(r"\w", t))


def sections(text):
    out, name = {}, "intro"
    for line in text.splitlines():
        if line.startswith("## "):
            name = line[3:].strip().lower()
            out.setdefault(name, [])
        elif not line.startswith("#"):
            out.setdefault(name, []).append(line)
    return {k: "\n".join(v) for k, v in out.items()}


def check(draft, source, sellers=(), limits=None):
    limits = limits or LIMITS
    lines, bad, review = [], 0, 0
    secs = sections(draft)
    for name, body in secs.items():
        n = words(body)
        lim = next((v for k, v in limits.items() if name.startswith(k)), None)
        if lim and n > lim:
            bad += 1
            lines.append("OVER   %s: %d words (limit %d)" % (name, n, lim))
        elif n:
            note = " (limit %d)" % lim if lim else ""
            lines.append("ok     %s: %d words%s" % (name, n, note))
    body = TODO.sub(" ", "\n".join(secs.values()))
    body = re.sub(r"(?m)^\s*\d+[.)]\s+", "", body)
    for s in sellers:
        body = re.sub(re.escape(s), " ", body, flags=re.I)
    for n in sorted(numbers(body) - numbers(source, True)):
        bad += 1
        lines.append("UNSOURCED number %s: not in your README, log or stated facts" % n)
    low, slow = body.lower(), source.lower()
    for w in CLAIMS:
        if has(low, w) and not has(slow, w):
            review += 1
            lines.append('REVIEW "%s": not in your sources; keep it only if it is not a claim' % w)
    thanks = next((b for k, b in secs.items() if k.startswith("thank")), draft)
    for s in sellers:
        if not has(thanks.lower(), s.lower()):
            bad += 1
            lines.append("NO THANKS for seller %s" % s)
    todos = TODO.findall(draft)
    if todos:
        lines.append("TODO   %d left: %s" % (len(todos), "; ".join(todos[:8])))
    return lines, bad, review, len(todos)


def git_log():
    cmd = ["git", "log", "-50", "--date=short", "--pretty=format:%ad %s"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 and r.stdout.strip() else None


def read(path):
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def selftest():
    src = "Snow Day Planner. Built 2025-12-18. 14 commits. 1,200 lines."
    draft = ("## Post\nWe built Snow Day Planner in 14 commits on 2025-12-18 with "
             "1200 lines. Thanks sharanya36. [TODO: demo link 99]\n## Blog\n"
             + "word " * 401 + "\nWe won with 500 users.\n## Thank-yous\n"
             "- sharanya36: Roamie wrote the day plan.\n## Next\n1. Test it with a club.\n")
    lines, bad, review, todo = check(draft, src, ["sharanya36", "dbakhru"])
    t = "\n".join(lines)
    tests = [
        ("sourced numbers pass", "number 14" not in t and "number 1200" not in t),
        ("dates match whole", "number 2025" not in t and "number 18" not in t),
        ("invented number flagged", "UNSOURCED number 500" in t),
        ("seller label digits ignored", "number 36" not in t),
        ("number inside TODO ignored", "number 99" not in t),
        ("list marker ignored", "number 1:" not in t),
        ("over-limit blog flagged", "OVER   blog" in t),
        ("post within limit", "ok     post" in t),
        ("claim words to review", review == 2),
        ("missing seller flagged", "seller dbakhru" in t and "seller sharanya36" not in t),
        ("TODO counted", todo == 1),
        ("won't is not won", not has("we won't stop", "won")),
    ]
    ok = 0
    for name, passed in tests:
        ok += bool(passed)
        print("%s  %s" % ("PASS" if passed else "FAIL", name))
    print("%d/%d passed" % (ok, len(tests)))
    return 0 if ok == len(tests) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check a recap draft against its sources.")
    ap.add_argument("draft", nargs="?", help="e.g. RECAP.md (give it first)")
    ap.add_argument("--sources", nargs="*", default=[], help="files; - reads stdin")
    ap.add_argument("--git", action="store_true", help="add last 50 commit dates and subjects")
    ap.add_argument("--sellers", default="", help="comma-separated seller labels")
    ap.add_argument("--post", type=int, default=LIMITS["post"])
    ap.add_argument("--blog", type=int, default=LIMITS["blog"])
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if not a.draft:
        ap.error("give the draft file first, e.g. RECAP.md")
    try:
        draft = read(a.draft)
        src = [read(p) for p in a.sources]
    except OSError as e:
        print("Cannot read: %s" % e)
        return 2
    if a.git:
        log = git_log()
        if log is None:
            print("note: no git log here; paste the log and pass it with --sources -")
        else:
            src.append(log)
    if not "".join(src).strip():
        print("No source text, so nothing can be checked. Use --sources README.md and/or --git.")
        return 2
    sellers = [s.strip() for s in a.sellers.split(",") if s.strip()]
    lines, bad, review, todo = check(draft, "\n".join(src), sellers,
                                     {"post": a.post, "blog": a.blog})
    print("Recap check: %s" % a.draft)
    print("\n".join(lines))
    print("Result: %d to fix, %d to review, %d TODO" % (bad, review, todo))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
