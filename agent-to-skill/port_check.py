#!/usr/bin/env python3
"""port_check.py: checks a skill folder ported from your own agent's prompt.
Standard library, no network, read-only. Author: AVemmos

  python3 port_check.py <skill_folder> --tests port_tests.json
  python3 port_check.py --selftest
port_tests.json is a list: [{"prompt": "...", "reply": "..."}], reply empty if none recorded.
"""
import argparse, json, os, re, sys, tempfile

EXT = (".md", ".txt", ".py", ".json", ".yaml", ".yml")
ADDRESS = re.compile(r"agent1q[0-9a-z]{20,}")
KEYS = re.compile(
    r"\b(?:sk|pk|rk)[-_][A-Za-z0-9_-]{16,}|\bgh[pousr]_[A-Za-z0-9]{20,}"
    r"|\bAKIA[0-9A-Z]{16}\b|\bAIza[\w-]{30,}|\bxox[abprs]-[A-Za-z0-9-]{10,}"
    r"|\beyJ[\w-]{10,}\.[\w-]{10,}|(?i:\bbearer\s+[\w.-]{20,})"
    r"|(?i:\b(?:api[_-]?key|secret|token|password|seed)\b\s*[:=]\s*['\x22]?[\w/+-]{16,})")
HOSTING = re.compile(r"(?i)24/7|always[- ]on(?:line)?\b|hosted on|uptime|chatmessage"
                     r"|agent address|asi:one|agentverse|mailbox|chat with (?:it|me) on")
NEGATED = re.compile(r"(?i)\b(?:no|not|never|without|cannot|nothing|removed)\b|n't")
QUOTES = str.maketrans("\u2018\u2019\u201c\u201d", "''\x22\x22")


def out(s=""):
    enc = sys.stdout.encoding or "utf-8"
    print(str(s).encode(enc, "replace").decode(enc))


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def norm(s):
    return re.sub(r"\s+", " ", str(s or "").translate(QUOTES)).strip().lower()


def frontmatter(text):
    m = re.match(r"\ufeff?---\s*\n(.*?)\n---\s*(?:\n|$)", text, re.S)
    if not m:
        return None
    fm, key = {}, None
    for line in m.group(1).splitlines():
        k = re.match(r"([A-Za-z_][\w-]*):\s*(.*)$", line)
        if k:
            key = k.group(1)
            fm[key] = k.group(2).strip()
        elif key and line[:1].isspace():
            fm[key] += " " + line.strip()
    return {k: re.sub(r"^[>|][-+]?\s*", "", v).strip().strip("'\x22") for k, v in fm.items()}


def check(folder, tests):
    r = {"fails": [], "leaks": [], "review": [], "notes": [], "shown": 0, "total": len(tests)}
    path = os.path.join(folder, "SKILL.md")
    if not os.path.isfile(path):
        r["fails"].append("no SKILL.md in " + folder)
        return r
    skill = read(path)
    fm = frontmatter(skill)
    if fm is None:
        r["fails"].append("SKILL.md does not start with a --- frontmatter block")
    else:
        name, desc = fm.get("name", ""), fm.get("description", "")
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
            r["fails"].append("name must be kebab-case, 64 characters or fewer: %r" % name)
        elif name != os.path.basename(os.path.abspath(folder)):
            r["fails"].append("name %r is not the folder name" % name)
        if not 40 <= len(desc) <= 1024:
            r["fails"].append("description must be 40 to 1024 characters, found %d" % len(desc))
        elif not re.search(r"(?i)\bwhen\b", desc):
            r["review"].append("description never says when to use the skill")
    if not re.search(r"(?im)^#{1,4}[ \t]+.*\blimits?\b", skill):
        r["fails"].append("SKILL.md has no Limits heading")
    files = []
    for root, dirs, names in os.walk(folder):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        files += [os.path.join(root, n) for n in sorted(names) if n.lower().endswith(EXT)]
    docs = norm(" ".join(read(p) for p in files if p.lower().endswith(".md")))
    if not tests:
        r["fails"].append("no test prompts given")
    for i, t in enumerate(tests, 1):
        prompt, reply = norm(t.get("prompt")), norm(t.get("reply"))
        if not prompt:
            r["fails"].append("test %d has no prompt" % i)
            continue
        if prompt in docs:
            r["shown"] += 1
        else:
            r["fails"].append("test %d prompt is not in the skill word for word: %s" % (i, prompt[:50]))
        if not reply:
            r["notes"].append("test %d has no recorded reply" % i)
        elif reply not in docs:
            r["review"].append("test %d reply is not in the skill word for word" % i)
    for p in files:
        rel = os.path.relpath(p, folder)
        for n, line in enumerate(read(p).splitlines(), 1):
            where = "%s:%d " % (rel, n)
            a, k, h = ADDRESS.search(line), KEYS.search(line), HOSTING.search(line)
            if a:
                r["leaks"].append(where + "agent address " + a.group()[:12] + "...")
            if k:
                r["leaks"].append(where + "possible key or secret " + k.group()[:4] + "...")
            if h and not NEGATED.search(line):
                r["review"].append(where + "hosting wording: " + h.group())
    return r


def report(folder, r):
    out("Checking " + folder)
    for label, key in (("FAIL", "fails"), ("LEAK", "leaks"), ("REVIEW", "review"), ("NOTE", "notes")):
        for item in r[key]:
            out("%s: %s" % (label, item))
    bad = bool(r["fails"] or r["leaks"])
    out("PORT CHECK: %s | examples %d of %d | leaks %d | review %d" % (
        "FAIL" if bad else "PASS", r["shown"], r["total"], len(r["leaks"]), len(r["review"])))
    return 1 if bad else 0


GOOD = """---
name: demo-skill
description: Removes duplicate headlines from a pasted list. Use when the user asks to dedupe headlines.
---
# Demo
## Reply shape
N lines in, M unique
## Examples
Prompt:
A raises $20M
A raises $20M!
Reply:
2 lines in, 1 unique
Prompt:
Rival ships SDK
Reply: [no recorded reply]
## Limits
It does not call the hosted agent on Agentverse.
"""


def selftest():
    tests = [{"prompt": "A raises $20M\n  A raises $20M!", "reply": "2 lines in, 1 unique"},
             {"prompt": "Rival ships SDK", "reply": ""}]

    def run(text, name="demo-skill"):
        with tempfile.TemporaryDirectory() as tmp:
            d = os.path.join(tmp, name)
            os.mkdir(d)
            with open(os.path.join(d, "SKILL.md"), "w", encoding="utf-8") as f:
                f.write(text)
            return check(d, tests)

    ok = run(GOOD)
    cases = [
        ("clean skill passes", not ok["fails"] and not ok["leaks"]),
        ("both examples found", ok["shown"] == 2),
        ("negated hosting line not flagged", not ok["review"]),
        ("missing reply noted", len(ok["notes"]) == 1),
        ("no frontmatter fails", run(GOOD.split("---\n", 2)[2])["fails"]),
        ("folder name mismatch fails", run(GOOD, "other-name")["fails"]),
        ("missing prompt fails", run(GOOD.replace("Rival ships SDK", "x"))["fails"]),
        ("missing Limits fails", run(GOOD.replace("## Limits", "## Notes"))["fails"]),
        ("agent address is a leak", run(GOOD + "agent1q" + "a" * 58 + "\n")["leaks"]),
        ("key is a leak", run(GOOD + "use sk-" + "A1b2" * 6 + "\n")["leaks"]),
        ("hosting claim goes to review", run(GOOD + "Hosted on Agentverse, 24/7.\n")["review"]),
        ("edited reply goes to review", run(GOOD.replace("1 unique", "one unique"))["review"]),
    ]
    passed = sum(1 for _, c in cases if c)
    for label, c in cases:
        out("%s  %s" % ("ok  " if c else "FAIL", label))
    out("selftest: %d/%d" % (passed, len(cases)))
    return 0 if passed == len(cases) else 1


def main():
    ap = argparse.ArgumentParser(description="Check a skill folder ported from your own agent's prompt.")
    ap.add_argument("folder", nargs="?")
    ap.add_argument("--tests")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.folder or not a.tests:
        ap.error("give a skill folder and --tests port_tests.json, or --selftest")
    try:
        tests = json.loads(read(a.tests).lstrip("\ufeff"))
        if not isinstance(tests, list) or not all(isinstance(t, dict) for t in tests):
            raise ValueError
    except (OSError, ValueError):
        out("cannot read %s: expected a JSON list of objects with prompt and reply" % a.tests)
        return 2
    return report(a.folder, check(a.folder, tests))


if __name__ == "__main__":
    sys.exit(main())
