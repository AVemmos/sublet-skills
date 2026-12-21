---
name: keep-alive-kit
description: Keep a local uAgent or any long-running script alive on the user's own machine. Writes a systemd user unit, launchd plist or Windows Task Scheduler XML with restart-on-crash, a fixed working directory and a log file, then prints lint, install, check and remove commands. Use when the user asks to run an agent as a service, restart it after a crash, start it at login, or keep it answering after the terminal is closed. Not for Agentverse-hosted agents or cloud deploys.
---

# Keep-Alive Kit

Author: AVemmos. `keepalive.py` in this folder (standard library, no network) writes one service file for the user's OS and prints the commands. It installs nothing and uses no sudo or admin rights. `KA` below means the full path to that script.

## Steps

1. Learn three things from the repo or by asking once: the start command the user types today, the folder they run it from, and a short name (lowercase letters, digits, hyphens).
2. Once per machine run `python3 KA --selftest` (try `python`, then `py`). Expect `selftest: 16/16 passed`; otherwise stop and show the output.
3. Check first; this writes nothing:
   `python3 KA --name NAME --dir PROJECT --check -- python agent.py`
   Everything after the bare `--` is the start command. The executable is pinned by full path, and your shell usually has no venv active. If PROJECT has `.venv/` or `venv/`, give its python as the command: `.venv/bin/python agent.py`, on Windows `.venv\Scripts\python.exe agent.py`. Show the script's lines unchanged. The last line reads PASS, WARN or FAIL. Fix every FAIL. Treat the "outside this project's venv" WARN as a FAIL unless the user says that python is intended. Explain any other WARN in one sentence.
4. Environment variables: a service does not see shell exports. If the code calls `load_dotenv()`, the fixed working directory is enough; prefer that. Otherwise add `--env-file .env` before the `--`. The script reads that file only to check line shapes, reports line numbers and never values, and stores only its path. Portable shape: `KEY=value`, one per line, optionally one pair of double quotes around the value; no `export`, no spaces around `=`, no backslashes, no inline comments. Fix each env WARN with the user: a skipped or altered seed line means a different agent address. Never open or print `.env` yourself, and never put a seed, key or token in the start command.
5. Write: the same command without `--check`. Output goes to `PROJECT/keepalive/` (same-name files are replaced): the service file (two on Windows) plus `NAME.commands.txt`. Logs go to `PROJECT/logs/NAME.log`. Paste the WROTE lines and the LINT / INSTALL / CHECK / REMOVE block exactly as printed. Suggest adding `keepalive/` and `logs/` to `.gitignore`.
6. LINT (Linux, macOS) only parses the file, so run it straight away. Run INSTALL or REMOVE only when the user asks. First the user stops the copy running in a terminal; otherwise the port clash makes the service restart in a loop.
7. After install run CHECK and read the log tail. `ModuleNotFoundError` there means the wrong python was pinned: REMOVE and go back to step 3. To prove the restart on request: Linux `systemctl --user kill NAME`, macOS `launchctl kill TERM gui/$(id -u)/com.keepalive.NAME`, Windows end the python process in Task Manager. Then show the new log lines.
8. To change the command: REMOVE, regenerate, INSTALL.

## What each OS gets

| OS | Files | Restart | Starts |
|---|---|---|---|
| Linux | NAME.service (systemd user unit) | Restart=always after 5 s | at login; at boot with the printed linger command |
| macOS | com.keepalive.NAME.plist | KeepAlive, 10 s throttle | at login |
| Windows | NAME.task.xml and NAME.keepalive.cmd | loop in the .cmd after 5 s | at logon of the current user |

Windows: the XML names the current user in the trigger and the principal so that a non-admin account can register it. Generated on another OS with `--os windows`, it holds a placeholder and an EDIT line is printed. A console window titled keepalive-NAME stays open; closing it stops the agent.

## Limits to state every time

- A sleeping, closed or switched-off machine runs nothing; this is not hosting.
- It restarts a process that exits. A hung agent that keeps running is not noticed; an uptime watcher covers that.
- A command that crashes on start restarts forever; the log says why.
- Linux log redirection needs systemd 240 or newer. On Windows `schtasks /end` can leave the python child running.
- Not run by the author on a real Linux, macOS or Windows install. The selftest checks generated text and runs the env loader under /bin/sh where there is one; LINT has systemd or plutil parse the file. The non-admin Windows import is the least certain part: if it answers Access is denied, say plainly that this path is unverified and offer an elevated prompt as the user's choice.
