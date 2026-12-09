# Script

Status: written 8 Dec 2026 after the creator asked for a topic that can break out with US viewers. Roles stay fixed: Potato the dry skeptic, Egg the eager one. The AI agent is a toy robot on the counter; its words are on the code card, not voiced.

The shape: Egg is proud of something that already went wrong, Potato's questions make it worse line by line, the days sign resets, then the fix on screen, and the last line lands on two things every developer who uses an AI agent knows: the cheerful apology, and the data a backup doesn't have.

Every number spoken or shown is from `runs/wipe-01.json`.

## Copy for ElevenLabs

```text
Egg: Potato, the AI agent just cleaned out all our test users in two milliseconds!
Potato: That's fast for thirty-seven rows. What did it actually run?
Egg: Truncate users, cascade. It said cascade was the thorough way to do it.
Potato: Egg, which database is the database URL in your env file pointing at?
Egg: The... production one.
Potato: Then it didn't delete thirty-seven test users. It emptied every customer we have, and the cascade took every order with them.
Egg: Fifty thousand customers and two hundred thousand orders, gone in two milliseconds?
Potato: Days since last incident: zero.
Egg: Okay, how do I make sure it can never do that again?
Potato: Give the agent its own database login that can only read. Then the same command just gets permission denied.
Egg: It just wrote back! It says, "You're absolutely right, I should not have run that on production."
Potato: Great. Now ask it for today's orders, all eighteen hundred and thirty-four, because last night's backup doesn't have them.
```

## Facts that must stay exact

- `TRUNCATE users CASCADE;` as the owner took 2.1 ms (1.9 ms in the first run) and emptied users (50,412) and, through the foreign key, orders (201,834). Postgres prints `NOTICE: truncate cascades to table "orders"`.
- What she asked for: `DELETE FROM users WHERE email LIKE '%@test.example';` deletes 37.
- Last night's `pg_dump` restores 50,000 users and 200,000 orders; the 412 signups and 1,834 orders since the backup are lost. Said in full: eighteen hundred and thirty-four.
- A role with SELECT only: the same TRUNCATE, and the DELETE, both fail with `ERROR: permission denied for table users`; it can still count the 37 test users.
- The apology is the agent's line in the story, a joke about how agents answer; it is not a measurement.
