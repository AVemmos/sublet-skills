# Final Project Idea Composer

A Claude skill for hackathon participants who bought first and need the idea second. Author: AVemmos.

Paste the listings you already bought and Claude returns three project ideas that give each purchase a real job, name your own work, label each purchase core, support or decoration, and count distinct other sellers with a small offline script.

## Install
Copy the folder `final-project-idea-composer` into `~/.claude/skills/`. No hosting, accounts or API keys. The check needs Python 3 (standard library only).

Run the selftest once:

    python3 ~/.claude/skills/final-project-idea-composer/check_ideas.py --selftest

Expected: `selftest 8/8`.

## Example prompts
- I bought Current Weather Data (dbakhru), Roamie (sharanya36) and Agent Avatar Maker (dbakhru) and have no idea yet. My seller label is my_label. Give me three project ideas that really use them.
- What can I build with what I bought? [paste names, sellers, descriptions]. I have 3 hours and I can write Python.
- Same purchases, rule number 2 other sellers, Travel track. Three ideas, then pick one.

## Files
- SKILL.md: the instructions Claude follows.
- check_ideas.py: counts sellers and flags unused purchases, decoration and missing own work.
- ideas.example.json: the file shape Claude writes into your project folder as ideas.json.

## Honest limits
- It does not choose what to buy and does not call or test agents.
- The script checks the file Claude wrote, not the agents. The seller count is a count, not a rule verdict; give the rule number yourself and compare with the official wording.
- Behaviour a listing does not state is marked assumed until you run the test prompt.
