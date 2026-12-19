#!/usr/bin/env python3
"""check_ideas.py - paper check for Final Project Idea Composer. Author: AVemmos.
Standard library only, no network, writes no files.
  python3 check_ideas.py ideas.json
  python3 check_ideas.py --selftest
"""
import json
import sys

LOADS = ("core", "support", "decoration")


def norm(s):
    return " ".join(str(s or "").lower().split())


def blank(s):
    t = norm(s)
    return not t or t.startswith("todo")


def need_of(data):
    n = data.get("need_other_sellers")
    return n if isinstance(n, int) and not isinstance(n, bool) and n > 0 else None


def check(data):
    problems, rows = [], []
    me = norm(data.get("my_label"))
    if blank(me):
        problems.append("my_label missing: your own listings cannot be excluded from the count")
    comps = {}
    for c in data.get("components") or []:
        name = norm(c.get("name"))
        if not name:
            problems.append("a component has no name")
            continue
        no_seller = blank(c.get("seller"))
        if no_seller:
            problems.append("no seller label for '%s': it is not counted" % c.get("name"))
        comps[name] = (c.get("name"), "" if no_seller else norm(c.get("seller")))
    need = need_of(data)
    for i, idea in enumerate(data.get("ideas") or [], 1):
        flags, seen, sellers, core, assumed = [], set(), set(), 0, 0
        for u in idea.get("uses") or []:
            n = norm(u.get("component"))
            if n not in comps:
                flags.append("unknown component '%s'" % u.get("component"))
                continue
            shown, seller = comps[n]
            seen.add(n)
            if norm(u.get("basis")) not in ("run", "listing"):
                assumed += 1
            load = norm(u.get("load"))
            if load not in LOADS:
                flags.append("%s: load must be core, support or decoration" % shown)
                continue
            if load == "decoration":
                flags.append("%s is decoration: the idea works the same without it" % shown)
                continue
            if blank(u.get("input")) or blank(u.get("output")):
                flags.append("%s: input or output not stated" % shown)
            core += load == "core"
            if seller and seller != me:
                sellers.add(seller)
        for n, (shown, _) in comps.items():
            if n not in seen:
                flags.append("%s is not used" % shown)
        if core == 0:
            flags.append("no core component")
        if blank(idea.get("own_work")):
            flags.append("own work not stated")
        if need is None:
            rule = "count only (no rule number given)"
        elif len(sellers) >= need:
            rule = "reaches your number (%d)" % need
        else:
            rule = "%d short of your number (%d)" % (need - len(sellers), need)
        rows.append({"title": idea.get("title") or "idea %d" % i, "sellers": sorted(sellers),
                     "core": core, "assumed": assumed, "flags": flags, "rule": rule})
    return rows, problems


def report(data):
    rows, problems = check(data)
    out = ["Idea check: %d purchases, %d ideas" % (len(data.get("components") or []), len(rows))]
    out += ["PROBLEM: " + p for p in problems]
    for r in rows:
        names = " (%s)" % ", ".join(r["sellers"]) if r["sellers"] else ""
        out += ["", "== " + r["title"],
                "  other sellers doing real work: %d%s" % (len(r["sellers"]), names),
                "  rule: " + r["rule"],
                "  core purchases: %d   assumed behaviours: %d" % (r["core"], r["assumed"])]
        out += ["  FLAG: " + f for f in r["flags"]] or ["  no flags"]
    if rows:
        best = min(rows, key=lambda r: (len(r["flags"]), r["assumed"], -len(r["sellers"])))
        out += ["", "Cleanest on paper: " + best["title"],
                "This checks the file, not the agents. A count is not a rule verdict."]
    return "\n".join(out)


def selftest():
    ok = {"load": "core", "basis": "run", "input": "x", "output": "y"}
    d = {"my_label": "me", "need_other_sellers": None, "components": [
        {"name": "A", "seller": "s1"}, {"name": "B", "seller": "S1 "},
        {"name": "C", "seller": "s2"}, {"name": "Mine", "seller": "me"}],
        "ideas": [{"title": "t", "own_work": "vote step", "uses": [
            dict(ok, component="a"),
            dict(ok, component="B", load="support", basis="listing"),
            {"component": "C", "load": "decoration", "basis": "assumed"},
            dict(ok, component="Mine")]}]}
    r = check(d)[0][0]
    tests = [r["sellers"] == ["s1"], r["core"] == 2, r["assumed"] == 1,
             any("decoration" in f for f in r["flags"]), r["rule"].startswith("count only")]
    d["need_other_sellers"] = 2
    tests.append("1 short" in check(d)[0][0]["rule"])
    d["ideas"][0]["uses"].pop(0)
    d["ideas"][0]["own_work"] = "TODO"
    f = check(d)[0][0]["flags"]
    tests += ["A is not used" in f, "own work not stated" in f]
    print("selftest %d/%d" % (sum(tests), len(tests)))
    return 0 if all(tests) else 1


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    if argv[1] == "--selftest":
        return selftest()
    try:
        with open(argv[1], encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError) as e:
        print("Cannot read %s: %s" % (argv[1], e))
        return 2
    if not isinstance(data, dict):
        print("Top level of the file must be a JSON object")
        return 2
    print(report(data))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
