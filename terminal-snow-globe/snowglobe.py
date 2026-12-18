#!/usr/bin/env python3
"""Terminal Snow Globe: your project name in an ASCII snow globe.

Standard library only. No network, writes no files. Author: AVemmos.
  python3 snowglobe.py My Project           animate until Ctrl-C
  python3 snowglobe.py My Project --still   one plain frame
  python3 snowglobe.py --selftest           offline checks
"""
import argparse
import os
import random
import sys
import time

BS, ESC, NL = chr(92), chr(27), chr(10)  # backslash, escape, newline
W = 34  # globe width in columns


def art(*rows):
    """Sprite rows, top to bottom. Write % where you want a backslash."""
    return [r.replace("%", BS) for r in rows]


# One tuple per globe row: (left glass, inside width, right glass).
SHAPE = [
    (".-~~~~~~~~~~~~-.", 0, ""),
    (".-'", 16, "'-."),
    (".'", 22, "'."),
    ("/", 26, BS),
    ("|", 28, "|"),
    ("|", 28, "|"),
    ("|", 28, "|"),
    ("|", 28, "|"),
    (BS, 26, "/"),
    ("'-.", 20, ".-'"),
]
AIR_TOP, AIR_BOTTOM, DRIFT_ROW = 1, 8, 9  # snow falls in rows 1-8

# name: (ANSI colour, sprite). The sprite's last row stands on row 8.
SCENES = {
    "tree": (32, art("   *   ", "  /^%  ", " /^o^% ", "/^^^o^%", "  |_|  ")),
    "cabin": (33, art("   _[]___  ", "  /      % ", " /________%",
                      " | [] |-| |", " |____|_|_|")),
    "snowman": (97, art("   _=_   ", "  (o.o)  ", " -( : )- ", " (  :  ) ")),
}


def interior(y):
    """Half-open column range that is inside the glass on row y."""
    left, inner, right = SHAPE[y]
    start = (W - len(left) - inner - len(right)) // 2 + len(left)
    return start, start + inner


def clean(name):
    name = "".join(c if c.isprintable() else " " for c in name)
    name = " ".join(name.split()) or "WINTERHACK"
    return name if len(name) <= 40 else name[:37] + "..."


def new_flakes(rng, count, chars):
    return [[rng.uniform(3, 31), rng.uniform(AIR_TOP, AIR_BOTTOM + 1),
             rng.choice(chars), rng.uniform(0.3, 0.9)] for _ in range(count)]


def step(rng, flakes):
    for f in flakes:
        f[0] += rng.choice((-0.5, 0, 0, 0.5))
        f[1] += f[3]
        if f[1] >= AIR_BOTTOM + 1 or not 3 <= f[0] < 31:
            f[0], f[1] = rng.uniform(3, 31), float(AIR_TOP)


def render(name, scene, flakes, color=False):
    tint, sprite = SCENES[scene]
    grid, kind = [], []
    for y, (left, inner, right) in enumerate(SHAPE):
        a, b = interior(y)
        fill = (":.::." * 8)[:inner] if y == DRIFT_ROW else " " * inner
        grid.append(list((" " * (a - len(left)) + left + fill + right).ljust(W)))
        kind.append([36] * a + [97] * inner + [36] * (W - b))
    blocked = set()
    top = AIR_BOTTOM - len(sprite) + 1
    x0 = (W - max(map(len, sprite))) // 2
    for i, srow in enumerate(sprite):
        y = top + i
        if y < AIR_TOP:
            continue
        a, b = interior(y)
        for j in range(len(srow) - len(srow.lstrip()), len(srow.rstrip())):
            if a <= x0 + j < b:
                grid[y][x0 + j], kind[y][x0 + j] = srow[j], tint
                blocked.add((x0 + j, y))
    for fx, fy, ch, _ in flakes:
        x, y = int(fx), int(fy)
        if AIR_TOP <= y <= AIR_BOTTOM and (x, y) not in blocked:
            a, b = interior(y)
            if a <= x < b:
                grid[y][x], kind[y][x] = ch, 97
    inner = max(24, len(name) + 4)
    total = max(W, inner + 2)
    shift = " " * ((total - W) // 2)
    lines = []
    for row, kinds in zip(grid, kind):
        if color:
            lines.append(shift + "".join(
                c if c == " " else ESC + "[%dm" % k + c
                for k, c in zip(kinds, row)) + ESC + "[0m")
        else:
            lines.append((shift + "".join(row)).rstrip())
    plaque = name.center(inner)
    if color:
        plaque = ESC + "[1;93m" + plaque + ESC + "[0m"
    pad = " " * ((total - inner - 2) // 2)
    lines.append(pad + "." + "-" * inner + ".")
    lines.append(pad + "|" + plaque + "|")
    lines.append(pad + "'" + "-" * inner + "'")
    return lines


def selftest():
    rng = random.Random(1)
    flakes = new_flakes(rng, 80, "*.+")
    f = render("Snow Day", "tree", flakes)
    same = render("Snow Day", "tree", new_flakes(random.Random(1), 80, "*.+"))
    glass = True
    for _ in range(200):
        step(rng, flakes)
        g = render("Snow Day", "cabin", flakes)
        glass = glass and all(g[y].strip().startswith(SHAPE[y][0])
                              and g[y].endswith(SHAPE[y][2]) for y in range(1, 10))
    long = render(clean("N" * 60), "tree", [])
    checks = [
        ("13 lines, none wider than 34", len(f) == 13 and max(map(len, f)) <= W),
        ("name on the plaque", "Snow Day" in f[11]),
        ("no escape codes in a still", ESC not in "".join(f)),
        ("same seed, same frame", f == same),
        ("glass intact after 200 steps", glass),
        ("every scene draws", all(
            SCENES[s][1][-1].strip() in render("x", s, [])[AIR_BOTTOM] for s in SCENES)),
        ("long name cut to 40", "N" * 37 + "..." in long[11]
         and len(set(map(len, long[10:]))) == 1),
        ("control characters removed", ESC not in clean("a" + ESC + "[31mb")),
    ]
    for label, ok in checks:
        print(("PASS  " if ok else "FAIL  ") + label)
    good = sum(1 for _, ok in checks if ok)
    print("selftest: %d/%d" % (good, len(checks)))
    return 0 if good == len(checks) else 1


def main(argv=None):
    p = argparse.ArgumentParser(description="Your project name in an ASCII snow globe.")
    p.add_argument("name", nargs="*", help="project name")
    p.add_argument("--still", action="store_true", help="print one plain frame and exit")
    p.add_argument("--markdown", action="store_true", help="still frame in a code fence")
    p.add_argument("--scene", choices=sorted(SCENES), default="tree")
    p.add_argument("--flakes", type=int, default=22, help="amount of snow, 0-80")
    p.add_argument("--chars", default="*.+", help="snowflake characters")
    p.add_argument("--seconds", type=float, default=0, help="stop after this long; 0 = Ctrl-C")
    p.add_argument("--fps", type=float, default=8)
    p.add_argument("--seed", type=int, help="same seed, same snowfall")
    p.add_argument("--no-color", action="store_true")
    p.add_argument("--selftest", action="store_true")
    a = p.parse_args(argv)
    if a.selftest:
        return selftest()
    name = clean(" ".join(a.name))
    seed = a.seed
    if seed is None:
        seed = sum(ord(c) * (i + 1) for i, c in enumerate(name))
    rng = random.Random(seed)
    chars = [c for c in a.chars if c.isprintable() and not c.isspace()] or ["*"]
    flakes = new_flakes(rng, max(0, min(a.flakes, 80)), chars)
    if a.still or a.markdown or not sys.stdout.isatty():
        frame = render(name, a.scene, flakes)
        if a.markdown:
            frame = ["```text"] + frame + ["```"]
        print(NL.join(frame))
        return 0
    if os.name == "nt":
        os.system("")  # switches on ANSI codes in the Windows console
    color = not a.no_color and "NO_COLOR" not in os.environ
    delay = 1.0 / max(1.0, min(a.fps, 30.0))
    end = time.time() + a.seconds if a.seconds > 0 else None
    out = sys.stdout
    out.write(ESC + "[?25l")
    try:
        while True:
            frame = render(name, a.scene, flakes, color)
            out.write(NL.join(frame) + NL)
            out.flush()
            if end and time.time() >= end:
                break
            time.sleep(delay)
            step(rng, flakes)
            out.write(ESC + "[%dA" % len(frame))
    except KeyboardInterrupt:
        pass
    finally:
        out.write(ESC + "[0m" + ESC + "[?25h")
        out.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
