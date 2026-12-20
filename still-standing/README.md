# Still Standing

Find every bought agent your repo calls, and which of those calls have nothing behind them when the agent goes offline. A Claude skill with one offline script. Author: AVemmos.

## What it does

- Scans your project for `agent1q...` addresses and follows constants such as `WEATHER` to the lines that call them.
- Marks each call site GUARDED, PARTIAL (timeout or retry only) or BARE from the words near it.
- Takes names and seller labels from `agents.json` if you have one.
- Writes DEPENDENCIES.md with one `If offline:` line per agent. Claude fills the TODOs by reading the code, or says the code does not settle it.

## Install

Copy the `still-standing` folder into `~/.claude/skills/`. Needs Python 3.7+. No network, accounts or API keys.

## Example prompts

- Which bought agents does this repo depend on, and what does the user see if each one is offline? Write DEPENDENCIES.md.
- Audit my agent calls for missing timeouts and fallbacks. Here are my listings: <paste>
- I added fallbacks. Rerun the dependency audit.

## Without Claude

    python3 still_standing.py --selftest    (expect: selftest 12/12)
    python3 still_standing.py . --agents agents.json

## Honest notes

- It never calls an agent, so it cannot tell you which ones are online.
- The guard check is a word match within 8 lines of the call (`--window` changes it), not control-flow analysis.
- Addresses reached through dicts, attributes, config or env vars show as untraced.
- Traced by hand by the author, not run on a live team repo. Run the selftest first.
