#!/usr/bin/env python3
"""Run It Again: static scan for a RUNBOOK.md. Standard library, no network.
Prints names, files and line numbers. Never opens .env; never prints an env value or
default. A scan writes nothing (--selftest uses a temp folder and removes it).
Author: AVemmos"""
import json, os, platform, re, shutil, sys, tempfile

SKIP = {"node_modules", "venv", "env", "__pycache__", "dist", "build", "site-packages"}
CODE = (".py", ".js", ".ts", ".jsx", ".tsx", ".mjs")
ENV_PY = re.compile(r"""(?:environ\.get|environ|getenv)\s*[\[(]\s*["']([A-Za-z_]\w*)["']\s*([,\])])(?!\s*=[^=])""")
ENV_JS = re.compile(r"process\.env\.([A-Za-z_]\w*)")
ENV_EX = re.compile(r"\s*(?:export\s+)?([A-Za-z_]\w*)\s*=")
PORT = re.compile(r"""(?:\bport["']?\s*[=:]\s*|--port[ =]|(?:localhost|127\.0\.0\.1|0\.0\.0\.0):|^EXPOSE\s+)(\d{2,5})\b""", re.I)
KINDS = ((re.compile(r"""__name__\s*==\s*["']__main__["']"""), "main guard"),
         (re.compile(r"\b(?:uvicorn|app|agent|bureau|server)\.run\("), "run call"),
         (re.compile(r"\b(?:FastAPI|Flask|Agent|Bureau)\("), "app object"))
DEP = re.compile(r"([A-Za-z0-9_.\-]+(?:\[[^\]]*\])?)\s*([^;#]*)")
MASK = re.compile(r"\b([A-Za-z_]\w*=)\S+")


def lines(path):
    try:
        if os.path.getsize(path) > 1000000:
            return []
        with open(path, encoding="utf-8", errors="ignore") as f:
            return f.read().splitlines()
    except OSError:
        return []


def dep(text, where, d):
    if "://" in text:
        d["skipped_dep_lines"] += 1
        return
    m = DEP.match(text.strip())
    if m:
        spec = m.group(2).strip()
        d["deps"].append({"name": m.group(1), "spec": spec, "exact": spec.startswith("=="), "where": where})


def section(text, name):
    m = re.search(r"^\[" + re.escape(name) + r"\]\s*$(.*?)(?=^\[|\Z)", text, re.M | re.S)
    return m.group(1).splitlines() if m else []


def pyproject(text, rel, d):
    m = re.search(r"""^requires-python\s*=\s*["']([^"']+)""", text, re.M)
    if m:
        d["python_pins"].append([m.group(1), rel])
    m = re.search(r"^dependencies\s*=\s*\[(.*?)\]\s*$", text, re.M | re.S)
    for _, t in re.findall(r"""(["'])(.+?)\1""", m.group(1) if m else ""):
        dep(t, rel, d)
    for t in section(text, "tool.poetry.dependencies"):
        m = re.match(r"([A-Za-z0-9_.\-]+)\s*=\s*(.+)", t)
        if m and m.group(1) == "python":
            d["python_pins"].append([m.group(2).strip("\"' "), rel])
        elif m and "://" in m.group(2):
            d["skipped_dep_lines"] += 1
        elif m:
            d["deps"].append({"name": m.group(1), "spec": m.group(2).strip(), "exact": False, "where": rel})
    for t in section(text, "project.scripts"):
        if "=" in t and not t.strip().startswith("#"):
            d["entries"].append({"where": rel, "kind": "script", "text": t.strip()[:100]})


def code(ls, rel, is_py, d):
    for i, t in enumerate(ls, 1):
        where = "%s:%d" % (rel, i)
        if is_py:
            found = [(m.group(1), m.group(2) == ",") for m in ENV_PY.finditer(t)]
            for rx, kind in KINDS:
                if rx.search(t):
                    d["entries"].append({"where": where, "kind": kind, "text": ""})
        else:
            found = [(m.group(1), False) for m in ENV_JS.finditer(t)]
        for name, has_default in found:
            e = d["env"].setdefault(name, {"where": [], "default": True})
            e["where"].append(where)
            e["default"] = e["default"] and has_default
        m = PORT.search(t)
        if m:
            d["ports"].append({"where": where, "port": int(m.group(1))})


def scan(root):
    d = {"root": os.path.basename(os.path.abspath(root)), "scanner_python": platform.python_version(),
         "python_pins": [], "deps": [], "skipped_dep_lines": 0, "locks": [], "env": {}, "env_example": None,
         "dotenv_present": False, "entries": [], "ports": [], "dependencies_md": False, "todo": []}
    example, me = set(), os.path.basename(__file__)
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x not in SKIP and not x.startswith("."))
        for fn in sorted(files):
            path, low = os.path.join(base, fn), fn.lower()
            rel = os.path.relpath(path, root).replace(os.sep, "/")
            if low == ".env":
                d["dotenv_present"] = True
            elif low in (".env.example", ".env.sample", ".env.template", "env.example"):
                d["env_example"] = rel
                example.update(m.group(1) for m in map(ENV_EX.match, lines(path)) if m)
            elif low in ("poetry.lock", "uv.lock", "pipfile.lock"):
                d["locks"].append(rel)
            elif low == "dependencies.md":
                d["dependencies_md"] = True
            elif low in (".python-version", "runtime.txt"):
                first = (lines(path) or [""])[0].strip()
                if first:
                    d["python_pins"].append([first, rel])
            elif re.match(r"requirements.*\.txt$", low):
                for i, t in enumerate(lines(path), 1):
                    t = t.split("#")[0].strip()
                    if t.startswith("-"):
                        d["skipped_dep_lines"] += 1
                    elif t:
                        dep(t, "%s:%d" % (rel, i), d)
            elif low == "pyproject.toml":
                pyproject("\n".join(lines(path)), rel, d)
            elif low in ("procfile", "dockerfile"):
                for i, t in enumerate(lines(path), 1):
                    where = "%s:%d" % (rel, i)
                    if (low == "procfile" and ":" in t and not t.startswith("#")) or re.match(r"\s*(CMD|ENTRYPOINT)\b", t):
                        d["entries"].append({"where": where, "kind": low, "text": MASK.sub(r"\1***", t.strip())[:100]})
                    m = PORT.search(t)
                    if m:
                        d["ports"].append({"where": where, "port": int(m.group(1))})
            elif low.endswith(CODE) and fn != me:
                code(lines(path), rel, low.endswith(".py"), d)
    d["example_names"] = sorted(example)
    for n, e in d["env"].items():
        e["in_example"] = n in example
    loose = sum(1 for x in d["deps"] if not x["exact"])
    need = sorted(n for n, e in d["env"].items() if not e["default"] and not e["in_example"])
    todo = d["todo"]
    if not d["python_pins"]:
        todo.append("Python version: no .python-version, runtime.txt or requires-python found")
    if not d["deps"]:
        todo.append("Packages: no requirements*.txt or pyproject dependencies found")
    elif loose and not d["locks"]:
        todo.append("Packages: %d without an exact version and no lock file, so the versions that worked are not recorded" % loose)
    if need:
        todo.append("Env vars read with no default and not in an example file: " + ", ".join(need))
    if not any(x["kind"] != "app object" for x in d["entries"]):
        todo.append("Entry point: no main guard, run call, Procfile, Dockerfile CMD or script found")
    return d


def report(d):
    exact = sum(1 for x in d["deps"] if x["exact"])
    req = sum(1 for e in d["env"].values() if not e["default"])
    files = len({x["where"].split(":")[0] for x in d["entries"] if x["kind"] != "app object"})
    out = ["RUN IT AGAIN: static scan of %s (nothing was run, no values read)" % d["root"], "", "PYTHON",
           "  scanner ran on %s (this machine; not proof of what the project used)" % d["scanner_python"]]
    out += ["  project asks for %s  [%s]" % (v, s) for v, s in d["python_pins"]] or ["  project pin: none found"]
    out += ["", "PACKAGES (%d, exact version on %d)" % (len(d["deps"]), exact)]
    out += ["  %-28s %s %s" % (x["where"], x["name"], x["spec"]) for x in d["deps"]]
    if d["skipped_dep_lines"]:
        out.append("  %d option or URL line(s) not printed; read them in the file" % d["skipped_dep_lines"])
    if d["locks"]:
        out.append("  lock file(s): " + ", ".join(d["locks"]))
    out += ["", "ENV VARS (%d names, %d REQUIRED = read with no default; values never read)" % (len(d["env"]), req)]
    for n in sorted(d["env"]):
        e = d["env"][n]
        out.append("  %-24s %-9s in example file: %-4s %s" % (n, "default" if e["default"] else "REQUIRED",
                   "yes" if e["in_example"] else "no", ", ".join(e["where"][:3])))
    out.append("  example file: %s | .env present: %s (never opened)" % (d["env_example"] or "none", "yes" if d["dotenv_present"] else "no"))
    unused = sorted(set(d["example_names"]) - set(d["env"]))
    if unused:
        out.append("  in example file but not read in scanned code: " + ", ".join(unused))
    out += ["", "ENTRY POINTS"] + (["  %-28s %s  %s" % (x["where"], x["kind"], x["text"]) for x in d["entries"]] or ["  none found"])
    out += ["", "PORTS"] + (["  %-28s %d" % (x["where"], x["port"]) for x in d["ports"]] or ["  none found (fine if nothing listens)"])
    out += ["", "DEPENDENCIES.md (Still Standing): " + ("found" if d["dependencies_md"] else "not found")]
    out += ["", "TODO"] + (["  - " + x for x in d["todo"]] or ["  none from the scan"])
    out.append("")
    out.append("RUNBOOK SCAN: python pin %s | deps %d (exact %d) | env %d (required %d) | entry files %d | ports %d | todo %d" % (
        "yes" if d["python_pins"] else "no", len(d["deps"]), exact, len(d["env"]), req, files,
        len({x["port"] for x in d["ports"]}), len(d["todo"])))
    return "\n".join(out)


def selftest():
    top = tempfile.mkdtemp()

    def put(name, body):
        p = os.path.join(top, name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(body)

    put("proj/requirements.txt", "uagents==0.22.5\nrequests>=2.31  # http\n--index-url https://name:pw@example.com/simple\n")
    put("proj/.python-version", "3.11\n")
    put("proj/.env.example", "API_KEY=\nOLD_FLAG=1\n")
    put("proj/.env", "API_KEY=supersecret\n")
    put("proj/Procfile", "web: TOKEN=abc123 python app.py --port 9000\n")
    put("proj/node_modules/x.py", 'os.getenv("IGNORED")\n')
    put("proj/app.py", 'import os\nKEY = os.environ["API_KEY"]\nPORT = int(os.getenv("PORT", "8000"))\n'
        'SEED = os.environ.get("AGENT_SEED")\nos.environ["MADE_HERE"] = "x"\ndef main(): pass\n'
        'if __name__ == "__main__":\n    app.run(port=5000)\n')
    put("toml/pyproject.toml", '[project]\nname = "demo"\nrequires-python = ">=3.10"\ndependencies = [\n'
        '  "uvicorn[standard]==0.30.1",\n  "tomli; python_version<\'3.11\'",\n]\n[project.scripts]\ndemo = "demo.main:run"\n')
    os.makedirs(os.path.join(top, "empty"))
    d, t, e = (scan(os.path.join(top, x)) for x in ("proj", "toml", "empty"))
    shutil.rmtree(top, ignore_errors=True)
    text = report(d)
    both = text + json.dumps(d)
    env = d["env"]
    checks = [
        ("python pin", d["python_pins"] == [["3.11", ".python-version"]]),
        ("packages and exact versions", [x["exact"] for x in d["deps"]] == [True, False]),
        ("option line counted, not printed", d["skipped_dep_lines"] == 1 and "pw@" not in both),
        ("env names", sorted(env) == ["AGENT_SEED", "API_KEY", "PORT"]),
        ("defaults", [env[n]["default"] for n in sorted(env)] == [False, False, True]),
        ("example file cross-check", bool(env.get("API_KEY", {}).get("in_example")) and not env.get("AGENT_SEED", {}).get("in_example", True) and "OLD_FLAG" in text),
        ("no values leak", "TOKEN=***" in text and not any(s in both for s in ("supersecret", "abc123", "8000"))),
        ("ports", sorted({x["port"] for x in d["ports"]}) == [5000, 9000]),
        ("entry points", [(x["where"], x["kind"]) for x in d["entries"]] == [("Procfile:1", "procfile"), ("app.py:7", "main guard"), ("app.py:8", "run call")]),
        ("count line", text.endswith("python pin yes | deps 2 (exact 1) | env 3 (required 2) | entry files 2 | ports 2 | todo 2")),
        ("pyproject", t["python_pins"] == [[">=3.10", "pyproject.toml"]] and [x["name"] for x in t["deps"]] == ["uvicorn[standard]", "tomli"] and [x["kind"] for x in t["entries"]] == ["script"]),
        ("empty folder", len(e["todo"]) == 3 and not e["deps"]),
    ]
    for label, ok in checks:
        print(("ok    " if ok else "FAIL  ") + label)
    good = sum(1 for _, ok in checks if ok)
    print("SELFTEST %d/%d" % (good, len(checks)))
    return 0 if good == len(checks) else 1


def main(argv):
    if "--selftest" in argv:
        return selftest()
    args = [a for a in argv if not a.startswith("--")]
    root = args[0] if args else "."
    if not os.path.isdir(root):
        print("Not a folder: %s" % root)
        return 2
    d = scan(root)
    print(json.dumps(d, indent=1) if "--json" in argv else report(d))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
