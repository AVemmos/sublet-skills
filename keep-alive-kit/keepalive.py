#!/usr/bin/env python3
"""keepalive.py: write a restart-on-crash service file for a local agent.
Writes files and prints commands; installs nothing. Standard library only. Author: AVemmos"""
import argparse, os, platform, plistlib, re, shutil, subprocess, sys, tempfile
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

NL, BS, QUOTES = "\n", chr(92), ("'", '"')
HOST = {"Darwin": "mac", "Windows": "windows"}.get(platform.system(), "linux")
NAME_RE = re.compile("^[a-z0-9][a-z0-9-]{0,39}$")
SECRET_RE = re.compile("(?i)seed|secret|token|passw|api[_-]?key|mnemonic")
ENV_RE = re.compile("^[A-Za-z_][A-Za-z0-9_]*=(.*)$")
SCRIPTS = (".py", ".js", ".ts", ".sh", ".cmd", ".bat")
NO_USER = "REPLACE-WITH-DOMAIN" + BS + "USER"
NS = "{http://schemas.microsoft.com/windows/2004/02/mit/task}"
TASK = """<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
<RegistrationInfo><Description>keepalive %(n)s</Description></RegistrationInfo>
<Triggers><LogonTrigger><Enabled>true</Enabled><UserId>%(u)s</UserId></LogonTrigger></Triggers>
<Principals><Principal id="Author"><UserId>%(u)s</UserId><LogonType>InteractiveToken</LogonType><RunLevel>LeastPrivilege</RunLevel></Principal></Principals>
<Settings><MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy><DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries><StopIfGoingOnBatteries>false</StopIfGoingOnBatteries><StartWhenAvailable>true</StartWhenAvailable><Enabled>true</Enabled><ExecutionTimeLimit>PT0S</ExecutionTimeLimit></Settings>
<Actions Context="Author"><Exec><Command>cmd.exe</Command><Arguments>%(a)s</Arguments><WorkingDirectory>%(w)s</WorkingDirectory></Exec></Actions>
</Task>
"""
# macOS env loader: reads KEY=value lines literally (nothing is executed), strips one pair of quotes.
SH_ENV = r'''f=$1; shift; cr=$(printf '\r')
while IFS= read -r l || [ -n "$l" ]; do
  l=${l%"$cr"}; k=${l%%=*}; v=${l#*=}
  case "$l" in *=*) ;; *) continue ;; esac
  case "$k" in ''|[0-9]*|*[!A-Za-z0-9_]*) continue ;; esac
  case "$v" in \"*\") v=${v#\"}; v=${v%\"} ;; \'*\') v=${v#\'}; v=${v%\'} ;; esac
  export "$k=$v"
done < "$f"
exec "$@"'''


def resolve(exe, wd):
    if os.sep in exe or (os.altsep and os.altsep in exe):
        p = os.path.abspath(os.path.join(wd, os.path.expanduser(exe)))
        return next((c for c in (p, p + ".exe") if os.path.isfile(c)), None)
    w = shutil.which(exe)
    return os.path.abspath(w) if w else None


def env_shape(path, target):
    """Check line shapes only. Messages carry line numbers, never values."""
    out = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip(NL)
            if not line.strip() or line.lstrip()[0] in "#;":
                continue
            m = ENV_RE.match(line)
            if not m:
                out.append("env line %d is not KEY=value (no export, no spaces around =); it will be skipped" % n)
                continue
            v = m.group(1)
            quoted = len(v) > 1 and v[0] in QUOTES and v[-1] == v[0]
            if BS in v or v != v.strip() or (not quoted and (" #" in v or v[:1] in QUOTES)):
                out.append("env line %d has a backslash, inline comment, stray quote or edge space; its value can differ between OSes" % n)
            elif quoted and v[0] == "'" and target == "windows":
                out.append("env line %d: Windows keeps single quotes; use double quotes" % n)
    return out


def check(name, argv, wd, target, envfile):
    """Return (argv with absolute executable or None, [(level, message)])."""
    out, exe = [], None
    if not NAME_RE.match(name or ""):
        out.append(("FAIL", "--name must be lowercase letters, digits and hyphens, at most 40"))
    if not os.path.isdir(wd):
        out.append(("FAIL", "working directory not found: " + wd))
    if not argv:
        out.append(("FAIL", "no start command given after --"))
    else:
        exe = resolve(argv[0], wd)
        out.append(("PASS", "command resolves to " + exe) if exe else ("FAIL", "command not found: " + argv[0]))
    venvs = [v for v in (".venv", "venv", "env") if os.path.isfile(os.path.join(wd, v, "pyvenv.cfg"))]
    if exe and venvs and "python" in os.path.basename(exe).lower():
        e = os.path.normcase(exe)
        if not any(e.startswith(os.path.normcase(os.path.join(wd, v)) + os.sep) for v in venvs):
            hint = venvs[0] + (BS + "Scripts" + BS + "python.exe" if target == "windows" else "/bin/python")
            out.append(("WARN", "the pinned python is outside this project's venv; give %s as the command" % hint))
    for i, a in enumerate(argv[1:], 1):
        if a.startswith("-") or "=" in a:
            if SECRET_RE.search(a):
                out.append(("WARN", "argument %d looks like a secret and would be written into the service file; use --env-file" % i))
        elif a.lower().endswith(SCRIPTS):
            ok = os.path.isfile(os.path.join(wd, a))
            out.append(("PASS" if ok else "FAIL", "script %s: %s" % ("found" if ok else "not found in the working directory", a)))
    if envfile and not os.path.isfile(envfile):
        out.append(("FAIL", "env file not found: " + envfile))
    elif envfile:
        out += [("WARN", m) for m in env_shape(envfile, target)]
    else:
        out.append(("NOTE", "a service does not see your shell's exported variables; use --env-file if the agent needs them and does not load a .env itself"))
    if " " in wd:
        out.append(("WARN", "the working directory contains a space; untested, prefer a path without spaces"))
    if target != HOST:
        out.append(("WARN", "target is %s but this machine is %s; paths were resolved here" % (target, HOST)))
    elif target == "linux" and not shutil.which("systemctl"):
        out.append(("WARN", "systemctl not found; this machine may not run systemd"))
    if target == "mac" and re.search("/(Documents|Desktop|Downloads)(/|$)", wd):
        out.append(("WARN", "macOS can block background agents from Documents, Desktop and Downloads; move the project if it cannot read its files"))
    return ([exe] + list(argv[1:]) if exe else None), out


def sd(s):
    s = s.replace(BS, BS + BS).replace("%", "%%").replace("$", "$$")
    if set(" '" + '"') & set(s):
        return '"' + s.replace('"', BS + '"') + '"'
    return s


def systemd_unit(name, argv, wd, log, envfile):
    p = lambda s: s.replace("%", "%%")
    u = ["[Unit]", "Description=keepalive " + name, "StartLimitIntervalSec=0", "", "[Service]",
         "WorkingDirectory=" + p(wd), "ExecStart=" + " ".join(sd(a) for a in argv),
         "Restart=always", "RestartSec=5", "Environment=PYTHONUNBUFFERED=1"]
    if envfile:
        u.append("EnvironmentFile=" + p(envfile))
    u += ["StandardOutput=append:" + p(log), "StandardError=append:" + p(log), "", "[Install]", "WantedBy=default.target", ""]
    return NL.join(u)


def launchd_plist(name, argv, wd, log, envfile):
    if envfile:
        argv = ["/bin/sh", "-c", SH_ENV, "keepalive", envfile] + argv
    d = {"Label": "com.keepalive." + name, "ProgramArguments": argv, "WorkingDirectory": wd,
         "RunAtLoad": True, "KeepAlive": True, "ThrottleInterval": 10,
         "StandardOutPath": log, "StandardErrorPath": log,
         "EnvironmentVariables": {"PYTHONUNBUFFERED": "1"}}
    return plistlib.dumps(d).decode("utf-8")


def windows_files(name, argv, wd, log, envfile, cmdpath, user):
    c = ["@echo off", "title keepalive-" + name, 'cd /d "' + wd + '"', "set PYTHONUNBUFFERED=1"]
    if envfile:
        c.append('for /f "usebackq eol=# tokens=1,* delims==" %%A in ("' + envfile + '") do set "%%A=%%~B"')
    c += [":loop", subprocess.list2cmdline(argv).replace("%", "%%") + ' >> "' + log + '" 2>&1',
          'echo [keepalive] process exited, restarting in 5 seconds >> "' + log + '"',
          "ping -n 6 127.0.0.1 > nul", "goto loop", ""]
    x = TASK % {"n": escape(name), "u": escape(user), "a": escape('/c "' + cmdpath + '"'), "w": escape(wd)}
    return x, NL.join(c)


def commands(target, name, first, log):
    q = lambda p: '"' + p + '"'
    if target == "linux":
        unit, d = name + ".service", "~/.config/systemd/user/"
        return {"lint": ["systemd-analyze --user verify " + q(first)],
                "install": ["mkdir -p " + d, "cp " + q(first) + " " + d, "systemctl --user daemon-reload",
                            "systemctl --user enable --now " + unit,
                            "loginctl enable-linger $USER   # optional: start at boot, keep running after logout"],
                "check": ["systemctl --user --no-pager status " + unit, "tail -n 20 " + q(log)],
                "remove": ["systemctl --user disable --now " + unit, "rm " + d + unit, "systemctl --user daemon-reload"]}
    if target == "mac":
        label, d, dom = "com.keepalive." + name, "~/Library/LaunchAgents/", "gui/$(id -u)"
        return {"lint": ["plutil -lint " + q(first)],
                "install": ["mkdir -p " + d, "cp " + q(first) + " " + d, "launchctl bootstrap " + dom + " " + d + label + ".plist"],
                "check": ["launchctl print " + dom + "/" + label + " | grep -E 'state|pid|last exit'", "tail -n 20 " + q(log)],
                "remove": ["launchctl bootout " + dom + "/" + label, "rm " + d + label + ".plist"]}
    tn = q("keepalive-" + name)
    return {"install": ["schtasks /create /tn " + tn + " /xml " + q(first), "schtasks /run /tn " + tn],
            "check": ["schtasks /query /tn " + tn + " /v /fo list", "powershell -command " + q("Get-Content '" + log + "' -Tail 20")],
            "remove": ["schtasks /end /tn " + tn, "schtasks /delete /tn " + tn + " /f"]}


def build(target, name, argv, wd, envfile):
    out, log = os.path.join(wd, "keepalive"), os.path.join(wd, "logs", name + ".log")
    j = lambda f: os.path.join(out, f)
    if target == "linux":
        files = {j(name + ".service"): systemd_unit(name, argv, wd, log, envfile)}
    elif target == "mac":
        files = {j("com.keepalive." + name + ".plist"): launchd_plist(name, argv, wd, log, envfile)}
    else:
        d, u = os.environ.get("USERDOMAIN"), os.environ.get("USERNAME")
        user = d + BS + u if HOST == "windows" and d and u else NO_USER
        x, c = windows_files(name, argv, wd, log, envfile, j(name + ".keepalive.cmd"), user)
        files = {j(name + ".task.xml"): x, j(name + ".keepalive.cmd"): c}
    return files, log, out


def write(path, text):
    kw = {"encoding": "utf-8", "newline": NL}
    if path.endswith(".xml"):
        kw = {"encoding": "utf-16"}
    elif path.endswith(".cmd"):
        kw = {"newline": chr(13) + NL}
    with open(path, "w", **kw) as f:
        f.write(text)


def selftest():
    t, res = tempfile.mkdtemp(), []

    def ok(label, cond):
        res.append(bool(cond))
        print(("ok    " if cond else "FAIL  ") + label)

    def lv(r, level):
        return [m for l, m in r if l == level]

    open(os.path.join(t, "agent.py"), "w").close()
    env, me = os.path.join(t, ".env"), sys.executable
    with open(env, "w") as f:
        f.write(NL.join(["# comment", 'AGENT_SEED="my seed phrase"', "PLAIN=S3CRETVALUE", "export KA_ZQ7=zq7zq7", ""]))
    argv, r = check("demo", [me, "agent.py"], t, HOST, env)
    ok("valid input passes", argv and not lv(r, "FAIL"))
    ok("odd env line warned by number, no value printed", any("line 4" in m for m in lv(r, "WARN")) and not any("zq7" in m or "S3CRET" in m or "seed phrase" in m for _, m in r))
    ok("bad name fails", lv(check("Bad Name", [me], t, HOST, None)[1], "FAIL"))
    ok("missing script fails", lv(check("demo", [me, "nope.py"], t, HOST, None)[1], "FAIL"))
    ok("missing command fails", check("demo", ["no-such-cmd-zq9"], t, HOST, None)[0] is None)
    w = check("demo", [me, "agent.py", "--seed=zq9zq9"], t, HOST, None)[1]
    ok("secret-looking argument warns, value not echoed", any("secret" in m for m in lv(w, "WARN")) and not any("zq9zq9" in m for _, m in w))
    vb = os.path.join(t, ".venv", "bin")
    os.makedirs(vb)
    for p in (os.path.join(t, ".venv", "pyvenv.cfg"), os.path.join(vb, "python"), os.path.join(t, "python")):
        open(p, "w").close()
    outside = lv(check("demo", ["./python", "agent.py"], t, HOST, None)[1], "WARN")
    inside = lv(check("demo", [".venv/bin/python", "agent.py"], t, HOST, None)[1], "WARN")
    ok("python outside the project venv warns, the venv's python does not", any("venv" in m for m in outside) and not any("venv" in m for m in inside))
    log = os.path.join(t, "logs", "demo.log")
    u = systemd_unit("demo", argv, t, log, env)
    ok("systemd unit restarts in a fixed directory", "Restart=always" in u and ("WorkingDirectory=" + t.replace("%", "%%")) in u and "EnvironmentFile=" in u)
    ok("systemd quoting", sd("a b") == '"a b"' and sd("50%") == "50%%" and sd("$X") == "$$X")
    p = plistlib.loads(launchd_plist("demo", argv, t, log, None).encode())
    ok("launchd plist keeps the exact arguments alive", p["KeepAlive"] is True and p["ProgramArguments"] == argv and p["WorkingDirectory"] == t)
    pt = launchd_plist("demo", argv, t, log, env)
    pe = plistlib.loads(pt.encode())["ProgramArguments"]
    ok("launchd env file goes through the sh loader by path", pe[0] == "/bin/sh" and pe[4] == env and pe[5:] == argv)
    if os.path.exists("/bin/sh"):
        probe = "import os; print(os.environ.get('AGENT_SEED'), os.environ.get('KA_ZQ7'))"
        got = subprocess.run(pe[:5] + [me, "-c", probe], stdout=subprocess.PIPE, universal_newlines=True).stdout.strip()
        ok("sh loader really sets the quoted multi-word value and skips the odd line", got == "my seed phrase None")
    else:
        ok("sh loader run skipped: no /bin/sh on this machine", True)
    cmdp, user = os.path.join(t, "demo.keepalive.cmd"), "PC" + BS + "me"
    x, c = windows_files("demo", argv, t, log, env, cmdp, user)
    root = ET.fromstring(x.encode("utf-16"))
    ids = [e.text for e in root.iter(NS + "UserId")]
    ok("task XML parses, runs the wrapper and names one user in trigger and principal", root.find(".//" + NS + "Command").text == "cmd.exe" and cmdp in root.find(".//" + NS + "Arguments").text and ids == [user, user])
    ok("wrapper loops, logs and unquotes env values", "goto loop" in c and log in c and "%%~B" in c)
    ok("env file values are never copied", not any("S3CRET" in s or "seed phrase" in s for s in (u, pt, x, c)))
    ok("commands for all three", all(all(commands(o, "demo", "f", log).values()) for o in ("linux", "mac", "windows")))
    shutil.rmtree(t, ignore_errors=True)
    print("selftest: %d/%d passed" % (sum(res), len(res)))
    return 0 if all(res) else 1


def main():
    ap = argparse.ArgumentParser(description="Usage: keepalive.py --name NAME --dir PROJECT [--check] -- python agent.py")
    ap.add_argument("--name")
    ap.add_argument("--dir", default=".")
    ap.add_argument("--os", choices=["linux", "mac", "windows"], default=HOST)
    ap.add_argument("--env-file")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("cmd", nargs="*")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    wd = os.path.abspath(os.path.expanduser(a.dir))
    envfile = os.path.abspath(os.path.join(wd, os.path.expanduser(a.env_file))) if a.env_file else None
    argv, results = check(a.name, a.cmd, wd, a.os, envfile)
    for level, msg in results:
        print(level + "  " + msg)
    fails = sum(1 for l, _ in results if l == "FAIL")
    warns = sum(1 for l, _ in results if l == "WARN")
    print("KEEPALIVE CHECK: %s | fail %d | warn %d" % ("FAIL" if fails else "WARN" if warns else "PASS", fails, warns))
    if fails or a.check:
        return 1 if fails else 0
    files, log, out = build(a.os, a.name, argv, wd, envfile)
    os.makedirs(out, exist_ok=True)
    os.makedirs(os.path.dirname(log), exist_ok=True)
    for path, text in files.items():
        write(path, text)
        print("WROTE " + path)
    first = list(files)[0]
    cmds = commands(a.os, a.name, first, log)
    text = NL.join(k.upper() + ":" + "".join(NL + "  " + c for c in v) for k, v in cmds.items()) + NL + "LOG: " + log
    if a.os == "windows":
        text += NL + "KEEP: the task runs the .cmd in " + out + "; keep that folder. A console window titled keepalive-" + a.name + " stays open; closing it stops the agent."
        if NO_USER in files[first]:
            text += NL + "EDIT: replace " + NO_USER + " (twice) in the XML with the output of whoami on the Windows machine before installing"
    cpath = os.path.join(out, a.name + ".commands.txt")
    write(cpath, text + NL)
    print("WROTE " + cpath)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
