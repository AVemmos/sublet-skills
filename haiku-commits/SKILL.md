---
name: haiku-commits
description: Writes the commit message for the user's staged git changes as a 5-7-5 haiku that still names the real change, plus a plain one-line summary for the commit body, with syllables counted by the bundled haiku_check.py script. Use when the user asks for a haiku commit, a commit haiku, to haiku their staged changes, a poetic or fun commit message, or a haiku for a pasted diff. Read-only until the user says to commit.
---

# Haiku Commits

Author: AVemmos. Turn the staged change into a 5-7-5 haiku that a teammate can still understand in `git log`. A script counts the syllables; never report your own count.

## Steps

1. **Read, do not touch.** Run only `git diff --staged --stat` and `git diff --staged` (first 400 lines if longer). Nothing that writes: no `git add`, `stash`, `reset` or `commit`.
   - Nothing staged: say so in one line and offer three choices: the user stages something, "haiku my unstaged changes" (then read `git diff`), or "Haiku this diff: <paste>". Do not stage for them.
   - Pasted diff or no git: work from the pasted text.
2. **Write PLAIN first.** One imperative line, 72 characters or fewer, saying what changed and where. If unrelated changes are staged together, PLAIN names the largest.
3. **Write the haiku** from PLAIN and the diff.
   - Three lines aiming at 5, 7 and 5 syllables, plain English, present tense.
   - Name the real change: at least one concrete thing from the diff (file, function, feature, setting) and what happened to it. One line may be a quiet image (snow, frost, morning); the other two carry the facts.
   - Nothing the diff does not show: no "tests pass" unless a test changed, no speed or user claims.
   - Kind: no jokes about people, authors, teammates, old code or its quality. A bug is weather that passed.
   - Private: no personal names, emails, links, hashes, tokens or keys from the diff.
   - Shell-safe: no double quotes, backticks, dollar signs or backslashes in the haiku or PLAIN.
4. **Count with the script** next to this file: `python3 haiku_check.py "line one" "line two" "line three"` (try `python` if `python3` is missing).
   - It prints every word with its count, then a `HAIKU CHECK:` line. `*` marks a word from the spoken-word table (JSON 2, CSV 3, API 3); `?` marks an acronym spelled out or a number.
   - A line misses: rewrite that line only and run again, up to 3 rounds. Prefer plain words over `?` words.
   - The script is plainly wrong about a word: add `--say word=n` and report it in NOTE. Never use `--say` just to force a pass.
5. **Reply with the block below**, pasting the script's `HAIKU CHECK:` line unchanged.

## Output block

```
<haiku line 1>
<haiku line 2>
<haiku line 3>

PLAIN: <one-line summary>
HAIKU CHECK: <pasted from the script>
COMMIT (not run): git commit -m "<line 1> / <line 2> / <line 3>" -m "<PLAIN>"
NOTE: <only in the cases listed below>
```

Whenever there is a haiku to show, the reply is this block and nothing else, apart from rows the user asks for with "show counts". The NOTE line appears only in these cases, and names which one applies:
- a `--say` override was used (give the word and the count);
- the script could not run (then write `HAIKU CHECK: not run, counted by hand`);
- a line still misses after 3 rounds (show the best attempt and the script's MISS line);
- the diff was cut at 400 lines, or mixes unrelated changes and the haiku names the main one;
- the diff seems to contain a key or password (name the file, never the value).

## Follow-ups (each also works as a first message)

- **another**: same facts, new haiku, checked again.
- **plain first**: for repos with commit rules. COMMIT becomes `-m "<PLAIN>" -m "<line 1> / <line 2> / <line 3>"`.
- **show counts**: paste the script's three per-line rows under the block.
- **commit it**: only now run the COMMIT command exactly as shown. Never add `--amend`, `--no-verify`, `-a` or a push. Report git's own output.
- **Haiku this diff: <paste>**: no git needed; COMMIT is still shown, not run.

## Example

Diff: `parser.py` gains one retry when a JSON request times out.

```
Staged changes settle
JSON parser learns to wait
one retry, then calm

PLAIN: Add one retry to JSON parser on timeout
HAIKU CHECK: 5-7-5 | target 5-7-5 | OK
COMMIT (not run): git commit -m "Staged changes settle / JSON parser learns to wait / one retry, then calm" -m "Add one retry to JSON parser on timeout"
```

## Honest limits to mention when relevant

Syllable counting is a heuristic for English, so suggest reading the haiku aloud once. The check proves the count, not that the poem is good or the summary complete. On first use, `python3 haiku_check.py --selftest` should print 18/18.
