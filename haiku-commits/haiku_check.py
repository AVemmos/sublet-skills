#!/usr/bin/env python3
"""haiku_check.py - count syllables per line and check 5-7-5.

Usage:
  python3 haiku_check.py "line one" "line two" "line three"
  python3 haiku_check.py "line one / line two / line three"
  python3 haiku_check.py --say sql=2 "one" "two" "three"   (how you say a word)
  python3 haiku_check.py --selftest                         (expect 18/18)
With no arguments it reads three lines from standard input.

Standard library only, no network, writes no files. Author: AVemmos.
Counting is a heuristic for English: read the haiku aloud once.
"""
import re
import sys

TARGET = (5, 7, 5)

# How these words are usually said aloud; plurals follow. Override: --say word=n
SAY = {
    "json": 2, "csv": 3, "api": 3, "url": 3, "sql": 3, "cli": 3, "ui": 2,
    "id": 2, "db": 2, "ci": 2, "pr": 2, "os": 2, "io": 2, "ok": 2,
    "yaml": 2, "toml": 2, "jpeg": 2, "uuid": 4, "gif": 1, "ram": 1,
    "src": 1, "tmp": 1, "env": 1, "oauth": 2, "readme": 2, "timeout": 2,
    "boolean": 3, "create": 2, "created": 3, "creating": 3, "react": 2,
    "client": 2, "quiet": 2, "idea": 3, "area": 3, "being": 2, "poem": 2,
    "every": 2, "evening": 2, "people": 2, "someone": 2, "something": 2,
    "sometimes": 2, "filename": 2, "codebase": 2, "namespace": 2,
    "homepage": 2, "baseline": 2, "reuse": 2, "reused": 2, "business": 2,
    "doesnt": 2, "isnt": 2, "didnt": 2, "wasnt": 2,
}

TOKEN = re.compile(r"[A-Z]+s?(?![a-z])|[A-Z]?[a-z]+|\d+")


def guess(w):
    """Vowel-group heuristic for one lowercase word."""
    w = re.sub(r"(?:^|(?<=[aeiou]))y(?=[aeiou])", "j", w)
    n = len(re.findall(r"[aeiouy]+", w))
    n += len(re.findall(r"(?<![tscgx])i[aou]|(?<![qg])ua|eo|yi|[eou]ing$", w))
    n -= len(re.findall(r"[^aeiouy]e(?=(?:ly|ful|less|ness)$)", w))
    if n > 1 and not re.search(r"[^aeiouyl]led$|[^aeiouy]les?$", w):
        if re.search(r"[^aeiouy]e$|[^aeiouytd]ed$|[^aeiouysxzcgh]es$", w):
            n -= 1
    return max(n, 1)


def count_word(tok, extra=None):
    """Return (syllables, mark): '' guessed, '*' table or --say, '?' spelled out or digits."""
    extra = extra or {}
    base = tok[:-1] if len(tok) > 2 and tok.endswith("s") and tok[:-1].isupper() else tok
    low = base.lower()
    for table in (extra, SAY):
        if low in table:
            return table[low], "*"
        if low.endswith("s") and low[:-1] in table:
            return table[low[:-1]], "*"
    if tok.isdigit():
        return sum(2 if d == "7" else 1 for d in tok), "?"
    if len(low) == 1:
        return (3 if low == "w" else 1), ""
    if (base.isupper() and len(base) <= 3) or not re.search("[aeiouy]", low):
        return sum(3 if c == "w" else 1 for c in low), "?"
    return guess(low), ""


def count_line(line, extra=None):
    clean = line.replace("'", "").replace("\u2019", "")
    parts = [(t,) + count_word(t, extra) for t in TOKEN.findall(clean)]
    return sum(p[1] for p in parts), parts


def check(lines, extra=None):
    lines = [x.strip() for x in lines if x.strip()]
    rows, problems = [], []
    if len(lines) != 3:
        problems.append("need 3 lines, got %d" % len(lines))
    for i, line in enumerate(lines[:3]):
        total, parts = count_line(line, extra)
        want = TARGET[i]
        rows.append((i + 1, total, want, parts))
        if total != want:
            side = "over" if total > want else "under"
            problems.append("line %d %s by %d" % (i + 1, side, abs(total - want)))
    return rows, problems


def report(rows, problems):
    for num, total, want, parts in rows:
        words = " ".join("%s(%d%s)" % p for p in parts)
        flag = "ok" if total == want else "MISS"
        print("line %d: %d/%d %-4s %s" % (num, total, want, flag, words))
    got = "-".join(str(r[1]) for r in rows) or "none"
    verdict = "OK" if not problems else "MISS (" + "; ".join(problems) + ")"
    print("HAIKU CHECK: %s | target 5-7-5 | %s" % (got, verdict))
    print("(* = spoken-word table or --say, ? = spelled out or a number; heuristic, read it aloud once)")


def selftest():
    cases = [("JSON", 2), ("CSV", 3), ("APIs", 3), ("merged", 1), ("handled", 2),
             ("files", 1), ("caches", 2), ("trying", 2), ("layout", 2),
             ("dialog", 3), ("action", 2), ("safely", 2),
             ("getUser v2", 5), ("it's a 404", 5)]
    results = [("%s = %d" % (text, want), count_line(text)[0] == want) for text, want in cases]
    good = ["Staged changes settle", "JSON parser learns to wait", "one retry, then calm"]
    short = ["Fixed a bug", "It works now", "Ship it"]
    results.append(("good haiku passes", check(good)[1] == []))
    results.append(("short haiku flagged", check(short)[1][:1] == ["line 1 under by 2"]))
    results.append(("two lines flagged", check(["a", "b"])[1][0].startswith("need 3")))
    results.append(("--say overrides table", count_word("SQL", {"sql": 2})[0] == 2))
    for name, ok in results:
        print("%-4s %s" % ("ok" if ok else "FAIL", name))
    passed = sum(1 for _, ok in results if ok)
    print("selftest: %d/%d" % (passed, len(results)))
    return 0 if passed == len(results) else 1


def main(argv):
    if "--selftest" in argv:
        return selftest()
    extra, lines = {}, []
    args = iter(argv)
    for a in args:
        if a == "--say":
            word, _, num = next(args, "").partition("=")
            if not word or not num.isdigit():
                print("usage: --say word=3")
                return 2
            extra[word.lower()] = int(num)
        elif a in ("-h", "--help"):
            print(__doc__)
            return 0
        else:
            lines.append(a)
    if not lines:
        lines = sys.stdin.read().splitlines()
    elif len(lines) == 1:
        lines = re.split(r"\s+/\s+|\n", lines[0])
    rows, problems = check(lines, extra)
    report(rows, problems)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
