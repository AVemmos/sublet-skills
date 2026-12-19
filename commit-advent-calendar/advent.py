#!/usr/bin/env python3
"""Commit Advent Calendar: 24 doors, each opening on one real commit subject.
Standard library only. One read-only git log call, no network. Author: AVemmos"""
import argparse, hashlib, html, os, random, re, subprocess, sys

MARK = "<!-- commit-advent-calendar -->"
ICONS = ["⛄", "🎄", "🔔", "🕯", "🎁", "✨", "🧦", "🦌", "🍪", "🧣", "☕", "🛷"]
LEAD = re.compile(r"^[0-9a-f]{7,40}\s+")
SKIP = re.compile(r"^(commit [0-9a-f]{7,40}\b|(author|date|merge|co-authored-by|signed-off-by):"
                  r"|merge (pull request|branch|remote-tracking|tag)\b)", re.I)
SCRUBS = [re.compile(p, re.I) for p in (
    r"\S+@\S+\.\S+",  # emails
    r"\b(?:https?://|www\.)\S+",  # links
    r"(?<![\w/])@[\w-]+",  # @mentions
    r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b",  # hashes
    r"\b(?=[\w+=-]*\d)[\w+=-]{32,}",  # long key-like tokens
)]

PAGE = """<!doctype html>
<!-- commit-advent-calendar -->
<html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>{{TITLE}}: Commit Advent Calendar</title>
<style>
body{margin:0;font-family:Georgia,serif;background:#0b1d33;color:#f4f7fb;text-align:center}
h1{font-weight:normal;margin:24px 12px 4px}
p{margin:4px 12px;color:#b9c7da}
.grid{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;max-width:980px;margin:18px auto;padding:0 12px}
.door{position:relative;min-height:120px;border:2px dashed #f4f7fb;border-radius:8px;background:#a3262e;color:#fff;font:inherit;cursor:pointer;padding:8px}
.door:nth-child(odd){background:#1f6b45}
.door:focus-visible,#all:focus-visible{outline:3px solid #ffd76a}
.num{font-size:34px}
.in{display:none;font-size:14px;line-height:1.3;overflow-wrap:anywhere}
.ico{display:block;font-size:24px}
.door.open{background:#fdf8ec;color:#1c2a3a;border:2px solid #ffd76a}
.door.open .num{position:absolute;top:4px;left:8px;font-size:13px}
.door.open .in{display:block}
#all{margin:8px;padding:6px 14px;font:inherit;border-radius:6px;border:1px solid #b9c7da;background:none;color:#f4f7fb;cursor:pointer}
@media(max-width:700px){.grid{grid-template-columns:repeat(4,1fr)}}
@media print{body{background:#fff}h1,p{color:#000}#all{display:none}.door{background:#fff!important;color:#000;border:1px solid #000}.door .in{display:block}.door .num{position:absolute;top:4px;left:8px;font-size:12px}}
</style></head><body>
<h1>{{TITLE}}</h1>
<p>{{NOTE}}</p>
<button id='all' type='button'>Open or close all doors</button>
<div class='grid'>
{{DOORS}}
</div>
<p>Made from commit subjects only. Click a door.</p>
<script>
var ds=document.querySelectorAll('.door');
function set(d,o){d.classList.toggle('open',o);d.setAttribute('aria-expanded',o)}
ds.forEach(function(d){d.addEventListener('click',function(){set(d,!d.classList.contains('open'))})});
document.getElementById('all').addEventListener('click',function(){var o=!document.querySelector('.door.open');ds.forEach(function(d){set(d,o)})});
</script></body></html>
"""


def scrub(s):
    for rx in SCRUBS:
        s = rx.sub("…", s)
    s = re.sub(r"(?:…\s*){2,}", "… ", re.sub(r"\s+", " ", s)).strip()
    if not re.search(r"[^\W\d_]", s):
        return ""
    return s if len(s) <= 90 else s[:89].rstrip() + "…"


def subjects(lines, oldest_first=False):
    """Clean raw log lines; return up to 24 subjects, oldest first."""
    lines = [l.strip() for l in lines if l.strip()]
    many = len(lines) >= 3 and sum(bool(LEAD.match(l)) for l in lines) * 5 >= len(lines) * 4
    out = []
    for l in lines:
        m = LEAD.match(l)
        if m and (many or re.search(r"\d", m.group())):
            l = l[m.end():]
        if SKIP.match(l):
            continue
        l = scrub(l)
        if l:
            out.append(l)
    return out[-24:] if oldest_first else out[:24][::-1]


def git_lines(repo):
    cmd = ["git", "-C", repo, "log", "-n", "80", "--no-merges", "--pretty=format:%s"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.splitlines() if r.returncode == 0 else None


def build(title, subs, in_order=False):
    seed = int(hashlib.sha256(title.encode("utf-8")).hexdigest()[:8], 16)
    order = list(range(1, 25))
    if not in_order:
        random.Random(seed).shuffle(order)
    n, doors = len(subs), []
    for day in order:
        has = day <= n
        icon = "❄" if not has else "⭐" if day == 24 else ICONS[(seed + day) % len(ICONS)]
        text = html.escape(subs[day - 1]) if has else "A quiet, snowy day."
        doors.append("<button type='button' class='door%s' aria-expanded='false'><span class='num'>%d</span>"
                     "<span class='in'><span class='ico' aria-hidden='true'>%s</span>%s</span></button>"
                     % ("" if has else " quiet", day, icon, text))
    if n == 0:
        note = "No commits yet, so every door holds a snowflake. Come back after your first commit."
    else:
        note = "Real commit subjects behind %d of 24 doors, oldest at door 1." % n
        if n < 24:
            note += " Doors without a commit hold a snowflake."
    return (PAGE.replace("{{TITLE}}", html.escape(title)).replace("{{NOTE}}", note)
            .replace("{{DOORS}}", "\n".join(doors)))


def selftest():
    res = []
    log = ["a1b2c3d Add door grid", "Merge pull request #4 from someone/branch",
           "Author: A Person <a@b.co>", "commit 0123456789abcdef0123456789abcdef01234567",
           "Fix timeout, thanks @sam (see https://x.example/1)",
           "Mail me@example.com about 9f8e7d6c5b4a", "9f8e7d6 12345"]
    s = subjects(log)
    j = " ".join(s)
    res.append(("hash prefix stripped, oldest first", len(s) == 3 and s[-1] == "Add door grid"))
    res.append(("emails, links, mentions, hashes, merges hidden",
                not any(x in j for x in ("@", "http", "9f8e", "someone", "Person", "sam", "0123456"))))
    big = subjects(["change number %d" % i for i in range(30)])
    res.append(("newest 24 kept, newest last",
                len(big) == 24 and big[-1] == "change number 0" and big[0] == "change number 23"))
    res.append(("oldest-first input", subjects(["first thing", "second thing"], True) == ["first thing", "second thing"]))
    res.append(("long subject trimmed", len(scrub("word " * 40)) <= 90))
    page = build("Test", big)
    nums = re.findall(r"class='num'>(\d+)<", page)
    straight = [str(i) for i in range(1, 25)]
    res.append(("24 doors, each number once", sorted(map(int, nums)) == list(range(1, 25))))
    res.append(("same title, same shuffled layout", page == build("Test", big) and nums != straight))
    res.append(("--in-order layout", re.findall(r"class='num'>(\d+)<", build("Test", big, True)) == straight))
    res.append(("fewer commits leave snowflake doors", build("T", ["one"]).count("door quiet") == 23))
    evil = build("<b>", ["<script>alert(1)</script>"])
    res.append(("subjects and title are escaped",
                "<script>alert" not in evil and "<b>" not in evil and "&lt;script&gt;" in evil))
    res.append(("no links or remote files in the page",
                "http" not in page and "src=" not in page and "@import" not in page and MARK in page[:400]))
    for name, ok in res:
        print(("PASS  " if ok else "FAIL  ") + name)
    good = sum(ok for _, ok in res)
    print("%d/%d" % (good, len(res)))
    return 0 if good == len(res) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="Write advent.html: 24 doors over your last commit subjects.")
    ap.add_argument("--repo", default=".", help="git repo to read (read-only)")
    ap.add_argument("--paste", metavar="FILE", help="read subjects from FILE or - (stdin) instead of git, newest first")
    ap.add_argument("--oldest-first", action="store_true", help="pasted lines are oldest first")
    ap.add_argument("--title", help="heading; default is the folder name")
    ap.add_argument("--out", default="advent.html")
    ap.add_argument("--in-order", action="store_true", help="doors 1 to 24 in order, not shuffled")
    ap.add_argument("--force", action="store_true", help="overwrite a file this script did not make")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if a.paste == "-":
        lines = sys.stdin.buffer.read().decode("utf-8", "replace").splitlines()
    elif a.paste:
        try:
            with open(a.paste, encoding="utf-8-sig", errors="replace") as f:
                lines = f.read().splitlines()
        except OSError as e:
            print("Cannot read %s: %s" % (a.paste, e.strerror))
            return 2
    else:
        lines = git_lines(a.repo)
        if lines is None:
            print("No git history found here (or git is missing). Paste your log instead: --paste FILE")
            return 2
    subs = subjects(lines, bool(a.paste) and a.oldest_first)
    title = a.title or os.path.basename(os.path.abspath(a.repo)) or "My Project"
    if os.path.exists(a.out) and not a.force:
        with open(a.out, encoding="utf-8", errors="replace") as f:
            if MARK not in f.read(400):
                print("%s exists and was not made by this script. Use --out or --force." % a.out)
                return 2
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(build(title, subs, a.in_order))
    print("Wrote %s: %d of 24 doors hold a commit, %d hold a snowflake." % (a.out, len(subs), 24 - len(subs)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
