# Keep-Alive Kit

A Claude skill that keeps a local uAgent (or any long-running script) running on your own machine. It writes the service file for your OS with restart-on-crash, a fixed working directory and a log file, and prints the commands to lint, install, check and remove it.

Author: AVemmos

## Install

Copy the `keep-alive-kit` folder into `~/.claude/skills/`. Needs Python 3.7+. No network, accounts or API keys.

## Example prompts

- Keep my agent alive. I start it with `python agent.py` from this folder, which has a .venv. Name it weather-agent.
- Check only: would `.venv/bin/python agent.py` work as a service here?
- My seed is in .env. Run the agent as a service without copying the seed anywhere.
- Show me how to remove the weather-agent service.

## Without Claude

```
python3 keepalive.py --selftest
python3 keepalive.py --name weather-agent --dir . --check -- .venv/bin/python agent.py
python3 keepalive.py --name weather-agent --dir . --env-file .env -- .venv/bin/python agent.py
```

Linux gets a systemd user unit, macOS a launchd plist, Windows a Task Scheduler XML tied to your user plus a restart-loop .cmd. Output goes to `keepalive/` (with `NAME.commands.txt`), logs to `logs/NAME.log`.

## .env rules with --env-file

`KEY=value`, one per line, optionally one pair of double quotes around the value. No `export`, no spaces around `=`, no backslashes, no inline comments. The check flags other lines by number and never prints a value. If your code calls `load_dotenv()`, you do not need `--env-file`.

## Honest limits

- It writes files and prints commands. It installs nothing and uses no sudo.
- A sleeping, closed or switched-off machine runs nothing.
- It restarts a process that exits, not one that hangs.
- Windows: a console window stays open, and closing it stops the agent.
- Not run by the author on a real Linux, macOS or Windows install; the non-admin Windows import is the least certain part. Run the selftest first (expect 16/16) and the printed LINT command before installing.
