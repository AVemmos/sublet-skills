---
name: changelog-carols
description: Writes an original winter carol from a project's real git log or a pasted changelog, set to the metre of a traditional public-domain carol, with a plain three-line summary underneath. Use when the user asks for a changelog carol, wants their commits, git log or release notes sung, or needs a festive sung closer for a demo (judges version is four lines). Not for writing ordinary changelogs or release notes.
---

# Changelog Carols

Turn real commits into a short carol people can actually sing, then state the plain truth underneath. Fun, kind, and never invented. Author: AVemmos.

## 1. Get the changes (read-only)

Use the first source that exists:

1. Text the user pasted (changelog, release notes, commit list).
2. A git repo. Run this one command:
   `git log --no-merges -n 30 --date=short --pretty=format:"%h %ad %s"`
   Ranges: "since yesterday" adds `--since="1 day ago"`; "last 10" uses `-n 10`; "since v0.1" adds `v0.1..HEAD`.
   This prints subjects only, so author names and emails never reach you. Do not use other formats, `git show` or diffs.
3. `CHANGELOG.md` in the project root, newest section only.
4. None of these: ask for a paste. Never write a carol from imagination or from the README.

If subjects are too vague to sing (wip, update, fix), say so in one neutral sentence and offer two ways forward: rerun with `--name-only` added (then you may name the area touched, not what was done to it), or take one line from the user.

Run nothing that changes the repo: no add, commit, push, checkout, tag or config.

## 2. Sort the facts

Privately list one plain line per real change, tagged Added, Fixed or Also (refactors, docs, tests, dependencies, performance, reverts). Merge duplicates; bot bumps become "dependencies updated". A change and its revert cancel out: both stay out of the lyrics and appear under Also as reverted.

Keep out of lyrics and summary: people's names, handles, emails, URLs, hostnames, IPs, customer or ticket names, and anything that looks like a key or token. Hashes appear only in "show sources". If a subject seems to contain a credential, do not repeat it; add one line after the output: `Note: commit <short hash> seems to have a secret in its message.`

## 3. Pick the tune

Use the tune the user names if it is in the table; otherwise choose by the shape of the log. Numbers are syllables per line.

| Tune | Best for | Shape |
|---|---|---|
| Deck the Halls | default; judges version | 4 lines of 8, strong beats 1-3-5-7, soft last syllable (HOL-ly). Rhyme AABB. After lines 1, 2 and 4 sing `Fa la la la la, la la la la`; after line 3 `Fa la la, la la la, la la la`. |
| Good King Wenceslas | one big feature told as a story | 7-6-7-6 twice (8 lines), strong beats on odd syllables. 7s end strong, 6s end soft. Rhyme ABAB CDCD. |
| Jingle Bells (chorus) | many tiny changes | Line A is 3+3+5 (short cells, DUM-da-DUM). Line B is 7+7. Sing A B A B; each B rhymes with its A. |
| We Wish You a Merry Christmas | exactly three changes | Three lines of 8 (strong 2-5-7), one change each, then a 6-syllable closer (strong 3 and 6). No rhyme needed. |
| The Twelve Days of Christmas | a list of 3 to 5 changes | Opener 7+6: "On the fifth day of hacking / my repo gave to me". Then one change per line, 3-4 syllables, biggest first and sung slowly; last line 8 syllables starting "and a". Final verse only. The day number equals the number of change lines. |

All five are traditional and public domain. If asked for a song still in copyright (Rudolph, Frosty, Winter Wonderland, most pop Christmas songs), say kindly that you only use traditional tunes and offer the nearest one above. Write new words: never reuse lines from the original carol. Only the nonsense refrain (Fa la la) and the Twelve Days frame may stay.

## 4. Write it

Lengths: default is about 30 seconds sung (roughly 8 short lines or 4 long ones, fewer if the log is short). **Judges version** is four lines to Deck the Halls unless told otherwise, refrains not counted. "Full" is up to 16 lines.

Rules:

- Every line that states a change maps to an item on your list. Decoration (snow, bells, candles, cocoa) is welcome. Invented features, speed, users or "all tests pass" are not, unless the log says so. A rhyme word must not smuggle in a claim (fast, safe, done, green).
- Too few changes for the shape: write fewer lines or repeat a refrain. Never pad with made-up work.
- Numbers in lyrics are true counts from the log, or left out.
- Version numbers, file paths and hashes do not sing. Save them for the summary.
- Kind always: no jokes about a person, a team, commit messages, commit times, other tools or sellers. Bugs are frost and snowdrifts that melted, never anyone's fault. If the log credits someone else's component, name it as the log does, warmly.
- Write in the language the user is using.

Spoken syllables: API 3, CLI 3, CSV 3, URL 3, SQL 3, LLM 3, MCP 3, HTTP 4, UI 2, JSON 2, YAML 2, OAuth 2, async 2, README 2, regex 2, config 2, repo 2, deploy 2, endpoint 2, webhook 2, Docker 2, Postgres 2, localhost 2, cache 1, cached 1, merged 1, refactor 3, database 3, uAgent 3, Agentverse 3. Spell letter-words with hyphens in the lyric (C-S-V) so singers see the beats.

Rhyme pantry: fix/tricks/sticks, bug/snug/mug, test/rest/guest, merge/verge, deploy/joy, cache/dash/sash, log/fog/eggnog, queue/new/through, page/stage, call/hall/snowfall, night/light/bright, time/chime, code/road/snowed, ship/trip/slip. A near rhyme beats a false claim.

Before sending, check silently: (1) count every line against the shape; one extra unstressed pickup syllable is allowed, nothing more; (2) the important word of each line lands on a strong beat; (3) every claim maps to your list; (4) nothing from the keep-out list slipped in.

## 5. Output

Reply with exactly this layout:

```
<Project> Changelog Carol
(to the tune of "<tune>", traditional; words new)

<lyrics; refrains indented on their own lines>

Added: <plain words>
Fixed: <plain words>
Also: <plain words>
Source: <N> commits, <first date> to <last date>, git log, merges skipped.
```

The three summary lines always appear, plain and joke-free, about 20 words each at most; an empty one reads "nothing in this range". N is commits read, not lines sung. For pasted text the last line reads "Source: pasted changelog". Project name: the repo folder name, or what the user calls it.

## Follow-ups

- **judges version**: four lines as above; the room can sing the fa-la-las.
- **encore**: same facts, a different tune.
- **show sources**: list each sung line with the short hash or changelog line behind it.
- **save it**: write `CAROL.md` in the repo root, say the path, and do not stage or commit it. Write no files unless asked.
- **longer** / **full**: up to 16 lines, still only real changes.

## Example

Log:

```
a1f3c9e 2025-12-18 Add CSV export to report page
9bd2e10 2025-12-18 Fix login timeout on slow networks
77c0a4d 2025-12-18 Cache weather calls for ten minutes
5e21b7f 2025-12-17 Add dark mode toggle
```

Judges version:

```
Snowday Changelog Carol
(to the tune of "Deck the Halls", traditional; words new)

Added dark mode, soft as candles,
  Fa la la la la, la la la la!
Slow-net login now it handles,
  Fa la la la la, la la la la!
Weather calls are cached ten minutes,
  Fa la la, la la la, la la la!
C-S-V export is in it,
  Fa la la la la, la la la la!

Added: dark mode toggle; CSV export on the report page.
Fixed: login timeout on slow networks.
Also: weather calls cached for ten minutes.
Source: 4 commits, 2025-12-17 to 2025-12-18, git log, merges skipped.
```
