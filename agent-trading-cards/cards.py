#!/usr/bin/env python3
"""Agent Trading Cards: cards.json -> cards.html. Standard library, no network. Author: AVemmos"""
import argparse, hashlib, html, json, os, re, sys

MARK = "<!-- agent-trading-cards -->"
TYPES = [("Frost", "#2b6f9e", "#d7ecf7"), ("Pine", "#2e6b3f", "#dcefdc"), ("Ember", "#a8431f", "#f8e0d2"),
         ("Cocoa", "#6b4a2f", "#eee0d0"), ("Tinsel", "#8a6d0a", "#f6edc4"), ("Aurora", "#5b3f9c", "#e4dcf5"),
         ("Gingerbread", "#99541c", "#f5e2c8"), ("Snowdrift", "#4a6072", "#e6edf2")]
BLANK = {"", "?", "unknown", "tbd", "todo", "n/a", "none", "null"}
CSS = """body{font-family:Georgia,serif;background:#eef2f5;margin:0;padding:8mm}
.top{font-family:sans-serif;margin-bottom:6mm}.top h1{margin:0;font-size:20px}
.sheet{display:grid;grid-template-columns:repeat(3,63mm);gap:1mm;margin-bottom:6mm}
.card{width:63mm;height:88mm;box-sizing:border-box;padding:2.5mm;border-radius:3mm;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.in{background:#fffdf8;height:100%;box-sizing:border-box;border-radius:2mm;padding:2mm 2.5mm;display:flex;flex-direction:column;overflow:hidden}
.row{display:flex;justify-content:space-between;font:7pt sans-serif;color:#667}
.art{height:19mm;margin:1.5mm 0;border-radius:2mm;display:flex;align-items:center;justify-content:center;font:bold 26pt sans-serif;letter-spacing:1mm}
h2{font-size:9.5pt;line-height:1.15;margin:0}p{margin:.8mm 0}.by{font:8pt sans-serif}
.own{background:#234;color:#fff;border-radius:2mm;padding:0 1.5mm;font-size:6.5pt}
.st{font:7.5pt sans-serif;padding:1mm 0;border-top:1px solid #ccd;border-bottom:1px solid #ccd}
.mv{font-size:7.5pt;line-height:1.25;flex:1;overflow:hidden}.mv i{color:#667}.ft{font-size:6pt}
@page{margin:6mm}@media print{body{background:#fff;padding:0}.top{display:none}
.sheet{margin:0;break-after:page;page-break-after:always}.sheet:last-child{break-after:auto;page-break-after:auto}}"""


class CardError(Exception):
    pass


def flat(s):
    return re.sub(r"\s+", " ", str(s)).strip()


def norm(s):
    return flat(s).lower()


def clip(s, n):
    return s if len(s) <= n else s[:n - 6].rstrip() + " [...]"


def load(data, source=None):
    """Validate cards.json. Raises CardError; never fills in a missing fact."""
    if not isinstance(data, dict) or not isinstance(data.get("cards"), list) or not data["cards"]:
        raise CardError("cards.json needs a non-empty 'cards' list")
    src = norm(source) if source else None
    me = norm(data.get("collector") or "")
    cards, warns, seen = [], [], set()
    for i, c in enumerate(data["cards"], 1):
        if not isinstance(c, dict):
            raise CardError("card %d is not an object" % i)
        raw = {k: flat(c.get(k) or "") for k in ("name", "seller", "move", "role")}
        name = raw["name"]
        if norm(name) in BLANK:
            raise CardError("card %d has no listing name" % i)
        if norm(raw["seller"]) in BLANK:
            raise CardError("card %d (%s) has no seller label. Copy it from the listing; it is never guessed." % (i, name))
        key = (norm(name), norm(raw["seller"]))
        if key in seen:
            raise CardError("card %d (%s) is listed twice" % (i, name))
        seen.add(key)
        price = c.get("price")
        if price is not None and (isinstance(price, bool) or not isinstance(price, (int, float)) or price < 0):
            raise CardError("card %d (%s): price must be a number of credits, or null if not recorded" % (i, name))
        if norm(raw["move"]) in BLANK:
            raw["move"] = ""
        checked = None
        if src is not None:
            missing = [k for k in ("name", "seller", "move") if raw[k] and norm(raw[k]) not in src]
            checked = not missing
            if missing:
                warns.append("card %d (%s): not found in the listing text: %s" % (i, name, ", ".join(missing)))
        cards.append({"name": clip(name, 70), "seller": clip(raw["seller"], 40), "price": price,
                      "move": clip(raw["move"], 150), "role": clip(raw["role"], 60),
                      "own": bool(me) and norm(raw["seller"]) == me, "checked": checked})
    project = clip(flat(data.get("project") or "My collection"), 60)
    return project, clip(flat(data.get("collector") or ""), 40), cards, warns


def seed(card):
    return hashlib.sha256((norm(card["name"]) + "|" + norm(card["seller"])).encode("utf-8")).digest()


def credits(p):
    if p is None:
        return "not recorded"
    n = int(p) if float(p).is_integer() else p
    return "%s credit%s" % (n, "" if n == 1 else "s")


def render_card(card, n, total):
    h, e = seed(card), html.escape
    tname, dark, light = TYPES[h[0] % len(TYPES)]
    a, b = 2 + h[2] % 5, 2 + h[3] % 6
    border = "repeating-linear-gradient(%ddeg,%s 0 %dpx,%s %dpx %dpx)" % (15 + h[1] % 150, dark, a, light, a, a + b)
    ini = "".join(w[0] for w in (re.findall(r"[A-Za-z0-9]+", card["name"]) or ["?"])[:2]).upper()
    if card["move"]:
        move = "<b>Special move</b> <i>(test prompt printed on the listing)</i><br>&ldquo;%s&rdquo;" % e(card["move"])
    else:
        move = "<b>Special move</b><br>A mystery: the listing prints no test prompt."
    return ('<div class="card" style="background:%s"><div class="in">'
            '<div class="row"><span>No. %02d/%02d</span><span style="color:%s">%s type</span></div>'
            '<div class="art" style="background:%s;color:%s">%s</div><h2>%s</h2><p class="by">by %s%s</p>'
            '<p class="st">Price paid: <b>%s</b>%s</p><p class="mv">%s</p>'
            '<div class="row ft"><span>#%s</span><span>%s</span></div></div></div>') % (
        border, n, total, dark, tname, light, dark, e(ini), e(card["name"]), e(card["seller"]),
        ' <span class="own">home-made</span>' if card["own"] else "", credits(card["price"]),
        "<br>Role: " + e(card["role"]) if card["role"] else "", move, h.hex()[:8],
        "matches pasted listing" if card["checked"] else "as typed")


def build(data, source=None):
    project, collector, cards, warns = load(data, source)
    e, total = html.escape, len(cards)
    sheets = ['<div class="sheet">%s</div>' % "".join(
        render_card(c, s + j + 1, total) for j, c in enumerate(cards[s:s + 9])) for s in range(0, total, 9)]
    others = {norm(c["seller"]) for c in cards if not c["own"]}
    summary = "%d card%s | other sellers: %d | sheets of nine: %d" % (
        total, "" if total == 1 else "s", len(others), len(sheets))
    who = "Collected by %s. " % e(collector) if collector else ""
    page = ('<!doctype html>\n%s\n<html lang="en"><head><meta charset="utf-8"><title>%s trading cards</title>'
            '<style>%s</style></head><body><div class="top"><h1>%s: agent trading cards</h1>'
            '<p>%s%s. Print at 100%% scale, nine per page.</p></div>%s</body></html>\n') % (
        MARK, e(project), CSS, e(project), who, e(summary), "".join(sheets))
    return page, summary, warns


def selftest():
    ok = {"project": "Snow Day", "collector": "me", "cards": [
        {"name": "Trail Weather", "seller": "north_labs", "price": 4, "move": "Weather in Truckee?"},
        {"name": "Poll <Maker>", "seller": "me", "price": 0}]}
    src = "Trail Weather by north_labs. Test prompt:  weather in\nTruckee?"
    page, summary, warns = build(ok, src)

    def refused(cards):
        try:
            build({"cards": cards})
        except CardError:
            return True
        return False

    tests = [
        ("two cards drawn", page.count('class="card"') == 2),
        ("other sellers counted by label", "other sellers: 1" in summary),
        ("own listing marked home-made", page.count("home-made</span>") == 1),
        ("html escaped", "Poll &lt;Maker&gt;" in page and "<Maker>" not in page),
        ("no test prompt is a mystery, not invented", page.count("A mystery") == 1),
        ("source check finds and flags", len(warns) == 1 and "card 2" in warns[0] and "matches pasted listing" in page),
        ("same input, same page", build(ok, src)[0] == page),
        ("seed ignores case, follows seller", seed({"name": "a ", "seller": "X"}) == seed({"name": "A", "seller": "x"}) != seed({"name": "A", "seller": "y"})),
        ("missing seller refused", refused([{"name": "X", "price": 1}]) and refused([{"name": "X", "seller": "unknown"}])),
        ("bad price refused, null allowed", refused([{"name": "X", "seller": "s", "price": "3"}]) and not refused([{"name": "X", "seller": "s", "price": None}])),
        ("duplicate refused", refused([{"name": "X", "seller": "s"}, {"name": "x", "seller": "S"}])),
        ("nine per sheet", build({"cards": [{"name": "C%d" % i, "seller": "s"} for i in range(10)]})[0].count('class="sheet"') == 2),
    ]
    for name, passed in tests:
        print(("ok   " if passed else "FAIL ") + name)
    good = sum(1 for _, passed in tests if passed)
    print("%d/%d" % (good, len(tests)))
    return 0 if good == len(tests) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="Write printable trading cards for the agents you bought.")
    ap.add_argument("cards", nargs="?", default="cards.json")
    ap.add_argument("-o", "--out", default="cards.html")
    ap.add_argument("--source", help="text file of pasted listings; name, seller and move are checked against it")
    ap.add_argument("--force", action="store_true", help="overwrite a file this script did not make")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    try:
        with open(a.cards, encoding="utf-8") as f:
            data = json.load(f)
        source = None
        if a.source:
            with open(a.source, encoding="utf-8") as f:
                source = f.read()
        page, summary, warns = build(data, source)
        if os.path.exists(a.out) and not a.force:
            with open(a.out, encoding="utf-8", errors="replace") as f:
                if MARK not in f.read(200):
                    raise CardError("%s exists and was not made by this script; use -o or --force" % a.out)
    except (OSError, ValueError, CardError) as err:
        print("REFUSED: %s\nNo file written." % err)
        return 2
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(page)
    for w in warns:
        print("AS TYPED: " + w)
    print("Wrote %s | %s" % (a.out, summary))
    return 0


if __name__ == "__main__":
    sys.exit(main())
