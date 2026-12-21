#!/usr/bin/env python3
"""Secret Snowflake: offline gift-swap draw. Standard library only. Author: AVemmos."""
import argparse, base64, codecs, contextlib, io, os, random, sys, tempfile

NL = chr(10)
TRIES, NODE_CAP = 2000, 200000
HINTS = ["something warm", "something to eat before New Year", "something small and silly",
         "something for their desk", "something that smells nice",
         "something to read on a cold evening", "something you would secretly like to keep"]
CARD = """      *   .   *
   SECRET SNOWFLAKE
      *   '   *

For: {giver}
Only {giver} should unfold this one.

You are giving a gift to (folded):
{folded}

To unfold: python3 swap.py --open {fn}
No Python? Take off the {pre} prefix and put the rest through any {tool}.
Snow whisper: {hint}.
{note}Keep it secret until the swap. Wrap badly, give kindly.
"""


class Stop(Exception):
    pass


def fold(name):
    if name.isascii() and not any(c.isdigit() for c in name):
        return "rot13:" + codecs.encode(name, "rot13")
    return "b64:" + base64.b64encode(name.encode("utf-8")).decode("ascii")


def unfold(text):
    kind, _, body = text.strip().partition(":")
    if kind == "rot13":
        return codecs.decode(body, "rot13")
    if kind == "b64":
        return base64.b64decode(body).decode("utf-8")
    raise ValueError("not a folded name")


def clean(raw):
    names = [" ".join(n.split()) for n in raw]
    if len(names) < 3:
        raise Stop("need at least 3 names; with 2 there is no secret")
    seen = set()
    for n in names:
        if ":" in n or not any(c.isalnum() for c in n):
            raise Stop("cannot use the name %r" % n)
        if n.casefold() in seen:
            raise Stop("two people are called %r; add an initial, like 'Sam K'" % n)
        seen.add(n.casefold())
    return names


def pairs(specs, names):
    by = {n.casefold(): n for n in names}
    out = set()
    for s in specs:
        a, sep, b = s.partition(":")
        a, b = " ".join(a.split()).casefold(), " ".join(b.split()).casefold()
        if not sep or a == b or a not in by or b not in by:
            raise Stop("--apart %r: write A:B with two different names from the list" % s)
        out.add(frozenset((by[a], by[b])))
    return out


def ok(order, apart):
    n = len(order)
    return all(frozenset((order[i], order[(i + 1) % n])) not in apart for i in range(n))


def draw(names, apart, rng):
    """One cycle: each gives to the next, the last to the first. None if nothing fits."""
    for _ in range(TRIES):
        order = names[:]
        rng.shuffle(order)
        if ok(order, apart):
            return order
    nodes = [0]

    def go(path, left):  # tight rules: randomised backtracking
        nodes[0] += 1
        if nodes[0] > NODE_CAP:
            raise OverflowError
        if not left:
            return None if frozenset((path[-1], path[0])) in apart else path
        opts = [x for x in left if frozenset((path[-1], x)) not in apart]
        rng.shuffle(opts)
        for x in opts:
            got = go(path + [x], [y for y in left if y != x])
            if got:
                return got
        return None

    return go(names[:1], names[1:])


def write_files(names, gives, out, note, rng):
    os.makedirs(out, exist_ok=True)
    used, made = set(), []
    for giver in names:  # typed order, so timestamps say nothing about the draw
        base = "".join(c if c.isalnum() else "-" for c in giver.lower()).strip("-")[:40]
        s, k = base, 2
        while s in used:
            s, k = "%s-%d" % (base, k), k + 1
        used.add(s)
        fn = "for-%s.txt" % s
        folded = fold(gives[giver])
        rot = folded.startswith("rot13:")
        text = CARD.format(giver=giver, folded=folded, fn=fn, hint=rng.choice(HINTS),
                           pre="rot13:" if rot else "b64:",
                           tool="ROT13 tool" if rot else "base64 decoder",
                           note="Note: " + note + NL if note else "")
        with open(os.path.join(out, fn), "w", encoding="utf-8", newline=NL) as f:
            f.write(text)
        made.append((giver, fn))
    return made


def run(a):
    names = clean(a.names)
    apart = pairs(a.apart, names)
    old = []
    if os.path.isdir(a.out):
        old = [f for f in os.listdir(a.out) if f.startswith("for-") and f.endswith(".txt")]
    if old and not a.force:
        raise Stop("%s already holds a draw; a second one would hand people two different "
                   "matches. Use another --out, or --force to replace it" % a.out)
    rng = random.Random(a.seed) if a.seed is not None else random.SystemRandom()
    try:
        order = draw(names, apart, rng)
    except (OverflowError, RecursionError):
        raise Stop("gave up after a long search; loosen the --apart rules")
    if order is None:
        raise Stop("no draw fits these --apart rules; remove one")
    n = len(order)
    gives = {order[i]: order[(i + 1) % n] for i in range(n)}
    for f in old:
        os.remove(os.path.join(a.out, f))
    made = write_files(names, gives, a.out, " ".join(a.note.split()), rng)
    print("SECRET SNOWFLAKE: %d names | 1 cycle | apart rules %d | files %d in %s | matches shown 0"
          % (n, len(apart), len(made), a.out))
    for giver, fn in made:
        print("  %s: %s" % (giver, fn))
    return 0


def open_card(path):
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        who = next((l[5:] for l in lines if l.startswith("For: ")), "You")
        line = next(l for l in lines if l.startswith(("rot13:", "b64:")))
        print("%s, you are giving a gift to: %s" % (who, unfold(line)))
        return 0
    except (OSError, ValueError, StopIteration):
        raise Stop("could not unfold %s" % path)


def selftest():
    global TRIES
    res = []

    def t(label, cond):
        res.append((label, bool(cond)))

    def stops(fn):
        try:
            fn()
        except Stop:
            return True
        return False

    ru = "".join(map(chr, (1052, 1072, 1088, 1080, 1103)))
    t("rot13 round trip", fold("Maya Lee").startswith("rot13:") and unfold(fold("Maya Lee")) == "Maya Lee")
    t("non-Latin and digit names use b64", unfold(fold(ru)) == ru and fold("R2").startswith("b64:"))
    t("folded text hides the name", all(n not in fold(n) for n in ("Maya", ru, "R2", "Zo" + chr(235))))
    names = ["Ana", "Ben", "Cy", "Dee", "Eli", "Flo"]
    apart = {frozenset(("Ana", "Ben")), frozenset(("Cy", "Dee"))}
    orders = [draw(names, apart, random.Random(s)) for s in range(200)]
    t("every draw is one cycle of everyone", all(sorted(o) == names for o in orders))
    t("apart rules hold in 200 draws", all(ok(o, apart) for o in orders))
    t("same seed, same draw", draw(names, set(), random.Random("x")) == draw(names, set(), random.Random("x")))
    t("impossible rules are reported", draw(names[:3], {frozenset(("Ana", "Ben"))}, random.Random(1)) is None)
    keep, TRIES = TRIES, 0
    o = draw(names[:4], apart, random.Random(3))
    TRIES = keep
    t("fallback search solves tight rules", o is not None and ok(o, apart))
    t("duplicate and too-few names are refused",
      stops(lambda: clean(["Sam", "sam", "Jo"])) and stops(lambda: clean(["A", "B"])))
    t("unknown name in --apart is refused", stops(lambda: pairs(["Ana:Zed"], names)))
    with tempfile.TemporaryDirectory() as d:
        out, buf, got, plain = os.path.join(d, "s"), io.StringIO(), {}, False
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            first = main(names + ["--out", out, "--seed", "7", "--apart", "Ana:Ben"])
            again = main(names + ["--out", out])
        files = sorted(os.listdir(out))
        for f in files:
            with open(os.path.join(out, f), encoding="utf-8") as h:
                body = h.read()
            giver = body.split("For: ")[1].splitlines()[0]
            got[giver] = unfold([l for l in body.splitlines() if l.startswith("rot13:")][0])
            plain = plain or got[giver] in body
        seen, cur = [], "Ana"
        for _ in names:
            seen.append(cur)
            cur = got[cur]
        listed = [l for l in buf.getvalue().splitlines() if l.startswith("  ")]
        buf2 = io.StringIO()
        with contextlib.redirect_stdout(buf2):
            main(["--open", os.path.join(out, files[0])])
    t("one file per person", first == 0 and len(files) == len(names))
    t("refuses to redraw over old files", again == 2)
    t("files form one cycle, apart rule kept",
      sorted(seen) == names and cur == "Ana" and got["Ana"] != "Ben" and got["Ben"] != "Ana")
    t("no match printed or stored in plain text", not plain and len(listed) == len(names)
      and all(got[l.split(":")[0].strip()] not in l for l in listed))
    t("--open unfolds one file", got["Ana"] in buf2.getvalue())
    for label, good in res:
        print("%s  %s" % ("ok  " if good else "FAIL", label))
    passed = sum(good for _, good in res)
    print("SELFTEST %d/%d" % (passed, len(res)))
    return 0 if passed == len(res) else 1


def main(argv=None):
    p = argparse.ArgumentParser(description="Secret Snowflake: offline gift-swap draw")
    p.add_argument("names", nargs="*", help="3 or more names; quote names with spaces")
    p.add_argument("--apart", action="append", default=[], metavar="A:B",
                   help="neither gives to the other; repeatable")
    p.add_argument("--note", default="", help="one line for every file, e.g. budget and date")
    p.add_argument("--out", default="secret-snowflake", help="folder for the files")
    p.add_argument("--seed", help="repeatable draw; anyone with seed and names can redo it")
    p.add_argument("--force", action="store_true", help="replace an earlier draw in --out")
    p.add_argument("--open", metavar="FILE", help="unfold your own file")
    p.add_argument("--selftest", action="store_true")
    a = p.parse_args(argv)
    try:
        if a.selftest:
            return selftest()
        return open_card(a.open) if a.open else run(a)
    except Stop as e:
        print("SECRET SNOWFLAKE: stopped: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    sys.exit(main())
