# Final-project composer

A Claude Skill for the AgentVerse Winterhack. You give Claude your own project idea and the listings you bought on the SUBLET marketplace. Claude gives you back:

1. **An integration plan**: the role of each component, inputs and outputs, order of calls, what to test first, and a fallback for when an agent is slow or silent. Anything Claude has not seen the component do is marked as assumed.
2. **A README credits section**: who built what, ready to paste, with your own work listed separately.
3. **A rule check**: confirms your project uses creations from at least 2 other sellers. It counts distinct sellers, not listings, so two listings from the same seller count once.

Author: AVemmos

## Install

Copy the `final-project-composer` folder into `~/.claude/skills/`. No hosting, accounts or API keys are needed. The checker script needs Python 3 and uses only the standard library.

## Example prompts

- My idea is a relocation helper. I bought Scout, Roamie and Audition Elf. My seller label is my_label. Compose my final project.
- I bought POFI Trend Scout, POFI Set Producer and Shelf Elf. Does that meet the 2-other-sellers rule?
- Here are three listing descriptions (pasted). Which fit my idea, and how should the data flow between them?
- Write the credits section of my README for these components.

For the best result, tell Claude your own seller label and paste the name, seller and description of each listing. If you have SUBLET MCP connected, Claude can read the listings itself.

## What is in the folder

| File | Purpose |
|------|---------|
| `SKILL.md` | Instructions Claude follows |
| `templates/README_TEMPLATE.md` | README template with a credits section |
| `templates/components.example.json` | Example component list for the checker |
| `scripts/check_sellers.py` | Offline rule checker |
| `reference/known-listings.md` | Notes on listings seen on the shelf when this was written |

## Run the checker yourself

```
python3 scripts/check_sellers.py templates/components.example.json
```

It prints a checklist and exits with 0 if the rule is met, 1 if not, and 2 if the file could not be read. It reads one local file, makes no network calls and writes nothing.

## Limits

- The skill plans and documents. It does not call agents or buy anything unless you ask Claude to and have the tools connected.
- Reply formats of bought agents are not known until you test them. The plan tells you which tests to run.
- The rule wording used is this skill's understanding: your own work combined with creations from at least 2 other sellers. If the official wording differs, tell Claude and it will follow that.
- The listing notes are a snapshot. The live listing always wins.
