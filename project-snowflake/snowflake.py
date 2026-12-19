#!/usr/bin/env python3
"""Project Snowflake: a six-fold SVG snowflake grown from a project name.
Standard library only, no network. Author: AVemmos."""
import argparse, hashlib, html, math, os, re, sys
import xml.etree.ElementTree as ET

PALETTE = ["#4aa3df", "#5bc0de", "#7aa7ff", "#56c1c9", "#8aa9e8", "#6cb6ff"]
COLOR_OK = re.compile("(#[0-9a-fA-F]{3,8}|[a-zA-Z]{3,20})")
CENTRES = ["open centre", "hexagon centre", "double-hexagon centre", "hexagon centre with a dot"]
TIPS = ["plain tips", "dot tips", "diamond tips", "forked tips"]
MINORS = ["no spikes between arms", "short spikes between arms", "dotted spikes between arms"]
MARK = "<desc>Project Snowflake"


def clean(name):
    return "".join(ch for ch in " ".join(name.split()) if ch.isprintable())


def f(x):
    return ("%.1f" % x).rstrip("0").rstrip(".")


def plan(name):
    """Every drawing decision, read from the SHA-256 of the normalised name."""
    b = hashlib.sha256(clean(name).casefold().encode("utf-8")).digest()
    n, R = 2 + b[0] % 3, 72 + b[1] % 19
    branches = []
    for i in range(n):
        d = R * (0.30 + 0.60 * (i + 0.8 * b[3 + i] / 255) / n)
        branches.append((d, min(d * (0.22 + 0.33 * b[7 + i] / 255), 94 - d)))
    return {"fp": b.hex()[:8], "R": R, "deg": 40 + b[2] % 31, "branches": branches,
            "centre": b[11] % 4, "hex": 10 + b[12] % 14, "tip": b[13] % 4,
            "width": 2.5 + (b[14] % 4) * 0.5, "color": PALETTE[b[15] % 6],
            "minor": b[16] % 3, "minor_len": 22 + b[17] % 24}


def facts(p):
    return "%d branch pairs at %d degrees, %s, %s, %s" % (
        len(p["branches"]), p["deg"], CENTRES[p["centre"]], TIPS[p["tip"]], MINORS[p["minor"]])


def stroke(p, size, override=None):
    """Line width in frame units; small flakes are thickened to about 1.5 px."""
    return override or max(p["width"], min(10.0, 300.0 / size))


def arm(p):
    """Path data for one arm pointing up, and its points (for the selftest)."""
    R, s, c = p["R"], math.sin(math.radians(p["deg"])), math.cos(math.radians(p["deg"]))
    segs = [((0, 0), (0, -R))]
    for d, l in p["branches"]:
        for side in (-1, 1):
            segs.append(((0, -d), (side * l * s, -d - l * c)))
    if p["tip"] == 2:
        segs += [((0, -R - 5), (4, -R)), ((4, -R), (0, -R + 5)),
                 ((0, -R + 5), (-4, -R)), ((-4, -R), (0, -R - 5))]
    elif p["tip"] == 3:
        segs += [((0, -R), (-5, -R - 5)), ((0, -R), (5, -R - 5))]
    path = " ".join("M%s %sL%s %s" % (f(a[0]), f(a[1]), f(b[0]), f(b[1])) for a, b in segs)
    return path, [pt for seg in segs for pt in seg]


def hexagon(r):
    return " ".join("%s,%s" % (f(r * math.sin(math.radians(60 * k))),
                               f(-r * math.cos(math.radians(60 * k)))) for k in range(6))


def svg(name, size=256, color=None, bg=None, label=False, width=None):
    p = plan(name)
    col, shown = color or p["color"], clean(name)
    one = '<path d="%s"/>' % arm(p)[0]
    if p["tip"] == 1:
        one += '<circle cx="0" cy="%d" r="3" fill="%s" stroke="none"/>' % (-p["R"], col)
    h = 224 if label else 200
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-100 -100 200 %d" width="%d" height="%d" role="img">'
           % (h, size, round(size * h / 200)),
           "<title>%s snowflake</title>" % html.escape(shown),
           "%s, fingerprint %s</desc>" % (MARK, p["fp"])]
    if bg:
        out.append('<rect x="-100" y="-100" width="200" height="%d" fill="%s"/>' % (h, bg))
    out.append('<g fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round">'
               % (col, f(stroke(p, size, width))))
    for k in range(6):
        out.append('<g class="arm" transform="rotate(%d)">%s</g>' % (60 * k, one))
    if p["minor"]:
        m = p["minor_len"]
        dot = '<circle cx="0" cy="%d" r="2.5" fill="%s" stroke="none"/>' % (-m, col) if p["minor"] == 2 else ""
        for k in range(6):
            out.append('<g class="minor" transform="rotate(%d)"><path d="M0 0L0 %d"/>%s</g>' % (30 + 60 * k, -m, dot))
    if p["centre"]:
        out.append('<polygon points="%s"/>' % hexagon(p["hex"]))
    if p["centre"] == 2:
        out.append('<polygon points="%s"/>' % hexagon(p["hex"] * 0.55))
    if p["centre"] == 3:
        out.append('<circle cx="0" cy="0" r="3.5" fill="%s" stroke="none"/>' % col)
    out.append("</g>")
    if label:
        text = shown if len(shown) <= 48 else shown[:45] + "..."
        fs = max(6.0, min(14.0, 300.0 / max(len(text), 1)))
        out.append('<text x="0" y="114" text-anchor="middle" font-family="sans-serif" font-size="%s" fill="%s">%s</text>'
                   % (f(fs), col, html.escape(text)))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def readme_line(name, out="snowflake.svg", width=120):
    return '<p align="center"><img src="%s" width="%d" alt="%s snowflake"></p>' % (
        html.escape(out, quote=True), width, html.escape(clean(name), quote=True))


def say(text):
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode("ascii", "xmlcharrefreplace").decode("ascii"))


def selftest():
    body = lambda n: svg(n).split("</desc>", 1)[1]
    a = body("Snow Day Planner")
    checks = [("same name, same flake", a == body("Snow Day Planner")),
              ("case and spacing ignored", a == body("  snow   DAY planner ")),
              ("200 names give 200 different drawings",
               len({body("project %d" % i) for i in range(200)}) == 200)]
    root = ET.fromstring(svg("Snow Day Planner", label=True, bg="#0b1d33"))
    arms = [g.get("transform") for g in root.iter() if g.get("class") == "arm"]
    checks.append(("well-formed SVG", root.tag.endswith("svg")))
    checks.append(("six arms, 60 degrees apart", arms == ["rotate(%d)" % (60 * k) for k in range(6)]))
    inside = True
    for i in range(300):
        pts = arm(plan("bounds %d" % i))[1]
        inside = inside and all(math.hypot(x, y) <= 96 for x, y in pts) and abs(sum(x for x, _ in pts)) < 1e-6
    checks.append(("300 flakes fit the frame and mirror left to right", inside))
    nasty = 'A&B <"x"> ``` ok'
    try:
        escaped = ET.fromstring(svg(nasty, label=True))[0].text == nasty + " snowflake"
    except ET.ParseError:
        escaped = False
    checks.append(("awkward characters escaped", escaped))
    checks.append(("README line is safe HTML",
                   'alt="Say &quot;hi&quot; &lt;b&gt; snowflake"' in readme_line('Say "hi" <b>')))
    checks.append(("colour input validated",
                   bool(COLOR_OK.fullmatch("#0b1d33")) and not COLOR_OK.fullmatch('red" x="')))
    p = plan("Snow Day Planner")
    checks.append(("small sizes get thicker lines", stroke(p, 256) == p["width"] < stroke(p, 32)))
    checks.append(("recognises its own files", MARK in svg("x") and MARK not in "<svg></svg>"))
    for label, ok in checks:
        print("%s  %s" % ("PASS" if ok else "FAIL", label))
    good = sum(1 for _, ok in checks if ok)
    print("selftest: %d/%d" % (good, len(checks)))
    return 0 if good == len(checks) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="Grow an SVG snowflake from a project name.",
                                 epilog="If the name starts with a dash, put -- before it.")
    ap.add_argument("name", nargs="*", help="project name")
    ap.add_argument("--out", default="snowflake.svg", help="output file, or - for stdout")
    ap.add_argument("--size", type=int, default=256, help="width in pixels")
    ap.add_argument("--color", help="stroke colour (default: chosen by the hash)")
    ap.add_argument("--bg", help="background colour (default: transparent)")
    ap.add_argument("--stroke", type=float, help="line width, 0.5 to 12 in a 200-unit frame")
    ap.add_argument("--label", action="store_true", help="print the name under the flake")
    ap.add_argument("--force", action="store_true", help="replace a file this script did not make")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    name = clean(" ".join(a.name))
    if not name:
        ap.error('give a project name, e.g. snowflake.py "Snow Day Planner"')
    for c in (a.color, a.bg):
        if c and not COLOR_OK.fullmatch(c):
            ap.error("colours must look like #1a2b3c or a plain name such as white")
    if not 16 <= a.size <= 4096:
        ap.error("--size must be between 16 and 4096")
    if a.stroke is not None and not 0.5 <= a.stroke <= 12:
        ap.error("--stroke must be between 0.5 and 12")
    art = svg(name, a.size, a.color, a.bg, a.label, a.stroke)
    if a.out == "-":
        say(art.rstrip("\n"))
        return 0
    if os.path.exists(a.out) and not a.force:
        try:
            with open(a.out, encoding="utf-8", errors="replace") as fh:
                old = fh.read(65536)
        except OSError:
            old = ""
        if MARK not in old:
            ap.error(a.out + " exists and was not made by Project Snowflake. "
                     "Choose another --out, or add --force to replace it.")
    with open(a.out, "w", encoding="utf-8") as fh:
        fh.write(art)
    p = plan(name)
    say("wrote %s  fingerprint %s" % (a.out, p["fp"]))
    say("shape: " + facts(p))
    say("README line: " + readme_line(name, a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
