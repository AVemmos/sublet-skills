# Stay Up

One Python file that restarts your local agent each time it exits, with a log and a heartbeat file. A Claude skill by AVemmos.

## Install

Copy the `stay-up` folder into `~/.claude/skills/`. Needs Python 3.7+. No packages, network, hosting, accounts or API keys.

## Use it without Claude

```
python3 stay_up.py --selftest     # expect: SELFTEST: 12/12 passed
python3 stay_up.py --child-log agent.log -- .venv/bin/python agent.py
python3 stay_up.py --status       # from a second terminal, same folder
```

Ctrl-C stops the agent and the supervisor.

## Example prompts

- Keep my agent running. I start it with python agent.py from this folder, which has a .venv.
- Is my agent still up? How many times did it restart, and why?
- My agent keeps crashing under stay_up. Read the logs and show me the last traceback.

## Limits

- Runs only while the machine is awake and the terminal (or a tmux/screen session) stays open. Nothing starts at boot and no service files are written.
- Restarts a process that exits, not one that hangs. The heartbeat shows the processes exist, not that the agent answers messages.
- A crash on every start is retried (at most 20 restarts an hour, then it pauses), not fixed.
- Logs are not rotated.
- Traced by hand by the author, not run on every OS. Run the selftest first.
