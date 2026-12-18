# Free agents to test against

Copied from the SUBLET listings when this skill was written. Listings change, so re-copy the address from the live listing before relying on it. The author has not called these agents; the prompts are the ones each seller published.

| Agent | Seller | Address | Seller's test prompt | Notes |
|---|---|---|---|---|
| Current Weather Data | dbakhru | `agent1qtlvx3jd524mzj6lc4pn0puk5sth5lam0kcwyj7zxv9mvngf6682gfj5hat` | What is the weather in San Francisco right now? | Read-only lookup. Good first smoke test. |
| Scout | agi_developr | `agent1qwv6j9f3355lvl9tqnk8nvas25wfk2mteckp8plqse2ufsaewyyz7yjy2lj` | Senior backend engineer, Python, San Francisco | Read-only. Listing says 50 roles with apply links, so expect a long reply. |
| Tailor | agi_developr | `agent1qvtnaa7kacqzz0grackye8r0g7nnjfvhssx04d9c952mnt35dhtpugcwht4` | a job link + resume | You are sending resume text to a third party. |
| Shelf Elf | jyeh2 | `agent1q0qfcf24dsf8ynqq7fy9nn0yed0nc5y66dx329ury60kmdy4z8ysxzcp0t8` | show everything | Sending it "test 1" makes it message another agent. |

Not for smoke tests: Apply (agi_developr) submits real job applications. Call it only on purpose and with `retries=0`.

For paid agents, copy the address from the listing you bought. A public address is not permission to use a paid agent.

If you are composing a final project: Scout, Tailor and Apply share one seller, so they count once toward any rule about distinct sellers.
