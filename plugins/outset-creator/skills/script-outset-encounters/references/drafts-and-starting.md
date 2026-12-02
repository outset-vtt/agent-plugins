# Encounter drafts and starting

## Contents

- [Prepare a draft](#prepare-a-draft)
- [Blockers](#blockers)
- [Start the encounter](#start-the-encounter)

## Prepare a draft

`list_scene_encounter_drafts` takes `campaignId` and `sceneId` and returns every draft of the scene as `{ draft, ready, blockers }`. `prepare_scene_encounter_draft` creates or continues one draft and returns the same object. From `draft`, carry `revision`, `participants[].id` and `initiative[].id` into the next call.

A draft made from tokens has predictable ids, so one call can create it and fill it: participant `<draftId>:participant:<n>` and initiative row `<draftId>:participant:<n>:initiative`, with `n` counting from 1 in `entityIds` order after duplicates are removed.

| Field | Use |
| --- | --- |
| `draftId` | A new id when you send `entityIds`; otherwise the id of an existing draft |
| `entityIds` | 1 to 100 token ids from `get_scene`. Creates the draft straight from those tokens, with no preset. A token that is hidden on the map joins as DMs only, so starting the encounter does not reveal it |
| `name` | Optional name for a draft created from tokens. The default is "Encounter" |
| `expectedRevision` | Required for an existing draft: its current `revision` |
| `placements[]` | `participantId`, `horizontalPosition` (world `[x, z]`), optional `elevationLevel`. For a participant with no token in the scene: a Collection monster, or a character or NPC that is not placed. A character or NPC whose token is in another scene also needs `moveConfirmed: true`, and starting moves that token here |
| `initiative[]` | `initiativeId` and `score`. An entered score is final. It also answers a pending player request or a player result waiting for review |
| `rollUnresolvedInitiative` | `true` rolls, with each creature's own rules, the unresolved rows that are set to roll. Every row of a draft made from tokens is set to roll. A preset draft's row follows its line's `initiativeBehavior`; party members added outside the preset's lines follow `defaultInitiativeBehavior`. Rows set to `manual` or `request-owner` are skipped and stay in `blockers` |
| `rollInitiativeIds` | Initiative row ids to roll whatever their setting, for a DM who wants dice on a manual row or a roll for an absent player |

Create a draft from three tokens in one call: enter the score Thorn's player rolled at the table (the third token) and roll for the bandits:

```json
{
  "campaignId": "<campaignId>",
  "sceneId": "<sceneId>",
  "draftId": "road-ambush-session-4",
  "name": "Road ambush",
  "operationId": "5e1c7a90-4b2d-4f6e-8a13-9c0d2e4f6a81",
  "entityIds": ["bandit-1", "bandit-2", "token-thorn"],
  "initiative": [
    { "initiativeId": "road-ambush-session-4:participant:3:initiative", "score": 17 }
  ],
  "rollUnresolvedInitiative": true
}
```

Continue a draft, here one from a preset: send its `draftId`, its `revision`, a new `operationId` and no `entityIds`. This call places a Collection monster, rolls the rows set to roll, and rolls one `manual` row the DM wants dice for:

```json
{
  "campaignId": "<campaignId>",
  "sceneId": "<sceneId>",
  "draftId": "goblin-ambush-session-4",
  "expectedRevision": 1,
  "operationId": "a84f2c6e-0d1b-4e3a-9f57-6b8c0d2e4f93",
  "placements": [
    { "participantId": "<participants[].id>", "horizontalPosition": [14, -6] }
  ],
  "rollUnresolvedInitiative": true,
  "rollInitiativeIds": ["<initiative[].id>"]
}
```

What one call does, in order: it saves the placements and scores, prepares placement privately (what opening the setup does in the app), then rolls. Players see nothing until `start_scene_encounter`.

- Preparing a draft cancels pending player initiative requests on the scene's other drafts. Prepare one draft at a time while players are rolling.
- Another DM who has this setup open in the app refuses the call with "<name> is editing this encounter." Wait for them. The calling DM's own open editor does not block it.
- Two participants at the same position are reported as `overlapping` placement. Nothing is moved for you; send a new position.
- The call is not replay-safe. It is a sequence of steps, not one transaction, and repeating an `operationId` does not return the first result. After a failure call `list_scene_encounter_drafts`, then call again with a new `operationId` and the draft's current `revision`. Steps that already ran are kept. A draft that now exists cannot be created again: omit `entityIds`. When a step fails after the call created the draft, the error ends with "The draft <id> was created and is at revision <n>. Retry without entityIds, with expectedRevision <n> and a new operationId."
- No MCP tool asks a player to roll. For a `request-owner` row the DM sends the request in the app, or you enter the score or roll it.

Every id in the call is checked before anything is written, so a wrong id creates no draft. Refusals you can fix from the message: "Encounter draft not found. Pass entityIds to create it from scene tokens.", "Scene token <id> is unavailable.", "Unknown participantId: ..." or "Unknown initiativeId: ..." (the message lists the ids the draft has), and a stale `expectedRevision` (the message gives the current revision).

## Blockers

A draft can start when `ready` is `true`. Otherwise each blocker is one sentence naming a participant or initiative row and its id.

| Blocker | Fix |
| --- | --- |
| "<name> (participant <id>) has no placement. Pass it in placements." | Send a position for that `participantId` |
| "... has stale placement", "conflicting placement" or "overlapping placement" | Send a new position. A stale `scene-token` participant's token was removed from the scene |
| "... is in another scene. Pass moveConfirmed: true in placements to move it here." | Confirm the move with the DM, then send the placement with `moveConfirmed: true` |
| "<name> (initiative <id>) needs a score." | Enter it in `initiative` or set `rollUnresolvedInitiative` |
| "... needs a score the DM enters, so rollUnresolvedInitiative skips it." | A `manual` row. Enter the DM's score in `initiative`, or name the row in `rollInitiativeIds` if the DM wants it rolled |
| "... needs its owner's roll, so rollUnresolvedInitiative skips it." | A `request-owner` row. Enter the player's score in `initiative`, have the DM request the roll in the app, or name the row in `rollInitiativeIds` on the DM's say |
| "... is waiting for a player's roll." or "... has a player result to review." | Wait and list the drafts again, or enter the score in `initiative` to answer for the player |
| "A participant shown to owners only has no owner. Change its audience in the app." | The DM changes it in the app, or fix the preset line and activate a new draft |
| "The party is still traveling to this scene. Finish the trip in the app." | The DM finishes the trip |

## Start the encounter

`start_scene_encounter` is a live-table action. Every player sees the encounter open at once, with each participant whose audience is `everyone`. Show the DM `ready`, `blockers`, the roster and the scores first, and call it only on the DM's go-ahead.

```json
{
  "campaignId": "<campaignId>",
  "sceneId": "<sceneId>",
  "draftId": "road-ambush-session-4",
  "expectedRevision": 4,
  "operationId": "d19b3e57-8c2a-4f40-b6e1-2a4c6e8f0b15"
}
```

`expectedRevision` is the `draft.revision` the last prepare or list call returned. Repeating the call with the same `operationId` is a safe retry. Its failures:

| Message | Cause |
| --- | --- |
| "End the Active encounter before beginning another." | The scene already has an Active encounter |
| "Encounter draft changed. Refresh and retry." | The revision is stale. Call `list_scene_encounter_drafts` and show the DM the draft again |
| "Resolve placement, initiative review, order, and audience issues before Begin." | `ready` is `false`. Read `blockers` |
| "Activate this draft and review placement before Begin." | The draft was never prepared. Call `prepare_scene_encounter_draft` |

After it starts, read [the Active encounter](active-encounter.md) for the live tools.
