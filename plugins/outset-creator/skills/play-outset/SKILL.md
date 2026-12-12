---
name: play-outset
description: Play at a live Outset table for the user, as a player or the DM. Use for "take my turn", "roll the save the DM asked for", "equip my shield", "what is waiting on me", "start the fight and run the goblins", or "set the scene for tonight". Not for building scenes, monsters, adventures or assets before a session; the other Outset skills cover those.
---

# Play Outset

Your agent can act at a live table for the user: take a character's turn, answer what the DM asked for, manage a character, explore a map, or run combat and the session as the DM. The table tools run in the user's own open Outset tab, so everyone at the table sees the result as if the user had done it.

## Before you start

- Tools: `list_tables`, `list_table_sessions`, `get_table`, `read_skill`.
- Scopes: `play:read` to look, `play:write` to act.
- The user needs Outset open in a browser tab on the campaign and scene. A background tab is fine. With no tab open, the table tools answer that Outset must be opened.
- If the Outset tools are missing, use `use-outset` to check the connection first.
- A connection approved only for play lists the table tools and nothing else. For building work, the user connects again and approves the wider access.

## Find the table

1. Call `list_tables`. It lists the campaigns and scenes the user has open, with their role in each.
2. If it lists none, ask the user to open Outset in their browser and try again. If they have it open, they may be signed in there with a different account: `list_table_sessions` names the account this connection uses.
3. If more than one table is open, ask which one. Carry its `campaignId` and `sceneId` into every call.

## Read the skill for the job

Outset serves a short guide for each kind of table work. Call `read_skill` with the one that fits before the first table tool, then follow it. Its description lists the guides currently offered; these are the ones at the time of writing:

| The user wants to | Guide |
| --- | --- |
| Play or plan a creature's turn in an encounter | `take-a-turn` |
| Answer a roll, save, question or choice the DM asked for, or finish a rest | `answer-requests-and-rest` |
| Check or change their character: gear, prepared spells, notes, companions | `manage-a-character` |
| Explore: doors, levers, chests, traps, portals, loot, distances | `explore-a-scene` |
| Run a fight as the DM | `run-combat` |
| Set a scene and keep the session moving as the DM | `run-a-session` |
| Change campaign settings, members or invite links, or check credits | `manage-a-campaign` |

A single request, such as "roll 1d20" or "how many hit points do I have", needs no guide. The tool descriptions are enough.

## Read the table

`get_table` returns the table as the user sees it: their role, the sheets they can use with actions and resources, the tokens in view with distances, the encounter and turn order, and what is waiting on them. After the first read, pass the revision back as `since` to get only what changed. With `wait`, the call holds until something changes, which is how to wait for the user's turn or another player's roll.

You know only what `get_table` and the tools return. If something is not there, the user cannot see it. Do not guess at hidden creatures, stats or rolls.

## Rules at the table

1. **Do what the user asked and stop.** One request is one action or one turn. Do not take a second action because the first failed.
2. **Never choose for the user.** Answer a question or a choice only with what they said.
3. **An attack roll does not decide a hit.** Give the total. The table calls the hit, and damage is rolled only when the user says it hit.
4. **Act only for creatures the table lists as the user's.** A DM's table lists every creature; a player's lists their own.
5. **Some things stay with the user.** Deleting a campaign, buying credits and changing a plan are done in Outset itself.

## Finish

**Verify.** Read the table again after acting and check that the change is there: the roll in the Log, the token on its new square, the request no longer waiting.

**Report.** Say what happened in a sentence or two: the roll totals, what changed, and what is still waiting on the user. If Outset was not open or the role did not allow the action, say that and what the user can do about it.
