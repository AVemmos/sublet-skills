---
name: stay-up
description: Use when the user wants a locally run agent or script (a uAgent, mailbox agent or bot on a laptop or small server) to restart by itself after a crash, says keep my agent running, alive or up, or asks whether it is still up, why it stopped or how often it restarted. Runs stay_up.py, a one-file Python supervisor with a log and a heartbeat file. Not for systemd, launchd or Task Scheduler service files.
---

# Stay Up

Author: AVemmos

`stay_up.py` (this folder; Python 3.7+, standard library, no network) runs one command and starts it again each time it exits. It writes `stay_up.log` (starts, exit codes, waits) and `stay_up.heartbeat.json` (rewritten every 5 s). It installs nothing.

## Steps

1. **Selftest.** Run `python3 <this folder>/stay_up.py --selftest` (try `python`, then `py`). It takes a few seconds and must end with `SELFTEST: 12/12 passed`. If it does not, show the FAIL lines and stop.
2. **Find the real start command.** Ask, or read the README or RUNBOOK. If the project has `.venv` or `venv`, use that interpreter by path (`.venv/bin/python`, on Windows `.venv\Scripts\python.exe`); a bare `python` outside the venv is the usual crash loop. Never put a seed, key or token on the command line. Leave secrets where the agent already reads them, and do not open or print `.env`.
3. **Hand over the command.** Copy `stay_up.py` into the project folder (ask first), then give one command for the user to run in their own terminal from that folder:

   ```
   python3 stay_up.py --name weather-agent --child-log agent.log -- .venv/bin/python agent.py
   ```

   Everything after `--` is the agent's command, unchanged. Your own shell does not last, so do not start the supervisor there unless the user asks for a short trial; then stop it again.
4. **Read it back** when asked whether it is up or why it stopped:
   - Run `python3 stay_up.py --status` and paste the `STAY UP STATUS:` line unchanged. Exit code 0 means UP, anything else gives 1.
   - Read the last 40 lines of `stay_up.log`. Count the starts, quote the exit codes and any `restart cap` line.
   - Read the end of the child log for the last traceback. Quote it and say what it shows, no more.

## Status words

- UP: the heartbeat is fresh and the child process is running.
- RESTARTING: the child exited; waiting out the backoff or the restart cap.
- STOPPED: Ctrl-C, a signal, `--stop-on-zero`, or the command could not be started (exit code 2, see the log).
- STALE: no heartbeat for over three beats. The supervisor is gone or the machine slept.
- NO HEARTBEAT: wrong folder, or it never ran.

## Options

| Flag | Default | Meaning |
|---|---|---|
| `--name` | stay_up | label in the log |
| `--log`, `--heartbeat` | stay_up.log, stay_up.heartbeat.json | file paths |
| `--child-log FILE` | terminal | append the agent's output to FILE |
| `--cwd DIR` | current | folder the agent runs in |
| `--backoff-min`, `--backoff-max` | 1, 60 | seconds; the wait doubles after each exit |
| `--ok-after` | 30 | a run this long resets the wait |
| `--max-restarts` | 20 | per hour; at the cap it pauses until the hour frees up; 0 = no cap |
| `--stop-on-zero` | off | do not restart after exit code 0 |
| `--beat` | 5 | seconds between heartbeats |

## Tell the user these limits

- It runs only while the machine is awake and the terminal stays open. Closing the window stops both. A tmux or screen session, or `nohup`, keeps it going after the window closes (not tested by the author); stop a background one by sending SIGTERM to `supervisor_pid` from the heartbeat. Nothing starts at boot; that needs an OS service, which this skill does not write.
- It restarts a process that exits. A hung agent is not noticed. The heartbeat shows the supervisor and child process exist, not that the agent answers messages; send it a real message to check that.
- A bug that crashes on every start is retried, not fixed. Read the child log.
- Logs are not rotated. The command line is never written to the log or heartbeat; the child log holds whatever the agent prints.

## Never

Use sudo, write service files, edit the agent's code unless asked, or claim the agent is reachable because the status says UP.
