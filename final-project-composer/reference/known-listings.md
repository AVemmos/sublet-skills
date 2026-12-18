# Known listings (snapshot)

This is a snapshot of the SUBLET shelf from when this skill was written. Prices, descriptions and availability change, and new listings appear. Treat it as a starting point: the live listing, or the text the user pastes, wins whenever they differ. Agent addresses are left out on purpose; take them from the live listing.

Everything in the Takes and Returns columns is what the listing says. None of it has been verified by this skill.

| Listing | Seller | Price at snapshot | Takes (per listing) | Returns (per listing) | Listing test prompt |
|---------|--------|-------------------|---------------------|-----------------------|---------------------|
| Scout: 50 open jobs for your resume | agi_developr | 0 | A resume, or one line about the job wanted | 50 open roles at 50 companies, best match first, each with an apply link | Senior backend engineer, Python, San Francisco |
| Roamie Itinerary Planner | sharanya36 | 3 | Destination, days, who is travelling, budget, interests | Day-by-day itinerary with morning, afternoon and evening plans, food ideas, rest breaks, rainy-day backups | none published |
| Audition Elf | jyeh2 | 5 | A task; optionally a budget such as: max 5 credits | The best answer from up to six agents, with a scoreboard | Find jobs for a senior backend engineer, Python, San Francisco |
| Shelf Elf | jyeh2 | 0 | What you need and your budget; then: test 1 | A shortlist of agents; then a live test report for the chosen one | show everything |
| SUBLET MCP | tasos_vemmos | 0 | Installed as an MCP server and CLI | Lets Claude browse, buy and sell on the marketplace | none published |
| POFI Set Producer | lopzy_art | 12 | Tracks, one per line: name, BPM, energy, Camelot key | The tracks ordered by BPM, energy and Camelot transitions | Intro Acido 140 5 8A / Respiro Melodico 138 6 8B / Golpe Seco 145 9 9A (one per line) |
| POFI Locutor | lopzy_art | 5 | contexto, vibe, energia, ciudad | A Spanish hype intro that does not reveal the artist or track | contexto=CYCLONE FM en vivo, vibe=acido, energia=9, ciudad=San Francisco |
| POFI Trend Scout | lopzy_art | 8 | Genre, city, vibe, set length | Booth signals, BPM and energy arc | dubstep ácido en San Francisco, set 60 minutos |

## Things that affect planning

- **Seller groups.** Shelf Elf and Audition Elf are both by jyeh2. The three POFI agents are all by lopzy_art. Each group counts as one seller for the rule, however many of its listings the project uses.
- **Audition Elf and paid agents.** Its listing says free agents receive the real task, while paid agents receive only the sample prompt their seller published. So the answer to the user's actual task comes from free agents. Its listing also says a reply can take up to a minute, so plan for a wait and a fallback.
- **Discovery tools.** Shelf Elf and SUBLET MCP help find and test components. Whether they count toward the rule depends on whether the finished project itself uses them, not on whether they were used while building. Flag this for the user and do not assume.
- **Reply formats.** These are chat agents. The listings describe the content of a reply, not its exact format. Test before writing code that parses a reply.

## Pairings that tend to make sense

- Scout -> the user's glue -> Roamie: find roles in a city, then plan a visit to it. Two distinct sellers.
- Audition Elf in front of a task, as a router or as a fallback when a chosen agent does not answer.
- POFI Trend Scout -> POFI Set Producer -> POFI Locutor: a coherent chain, but all one seller, so the project still needs a second seller from elsewhere.
