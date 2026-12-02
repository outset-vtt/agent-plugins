# The Active encounter

Read and drive an encounter after `start_scene_encounter` or the DM has begun it. Every tool here except `get_scene_encounter` changes what players see at once; call them only on the DM's instruction.

`get_scene_encounter` returns the encounter as the calling DM sees it. When none is running the response has no `result`; that is not an error. Fields:

| Field | Use |
| --- | --- |
| `encounterId`, `revision` | Send `revision` as `expectedRevision` on the next live write |
| `round`, `currentEntryId`, `currentTurnLabel` | Where the encounter is |
| `entries[]` | `id`, `name`, `initiative`, `order`, `active`, `defeated`, `unconscious`, `audience`, `actorSheetId`, `entityId` |
| `pausedBy` | Present while a DM is editing the roster in the app. Live writes fail until it clears |

Advance the turn:

```json
{
  "campaignId": "<campaignId>",
  "sceneId": "<sceneId>",
  "expectedRevision": 14,
  "operationId": "c7e2a9b4-1d35-4e6f-b8a0-93f4d2c1e5a6",
  "direction": "next"
}
```

- `next` resolves the current actor's turn-end rules and the next actor's turn-start rules (for example, effects that expire at end of turn), then moves the turn. Defeated and ineligible entries are skipped. When no eligible entry remains, end the encounter.
- `previous` is a correction. It moves the turn pointer back and does not undo hit points, conditions, rolls or the rules that already fired.
- One call moves one turn. Read the new `revision` before the next call.

`set_scene_encounter_entry_state` corrects one row. Send `entryId` from `entries[].id` and at least one of:

| Field | Effect |
| --- | --- |
| `defeated` | `true` marks the entry defeated for this encounter and skips its turns. It does not change hit points or conditions. `false` restores it |
| `unconscious` | Shows the marker. The entry still takes turns |
| `score` | Replaces the initiative score |
| `eligibilityOverride` | `ineligible` skips the entry, `eligible` forces it into the order, `null` clears the override |

`end_scene_encounter` takes the current `expectedRevision` and an `operationId`. It returns the archive. Tokens, positions, hit points, conditions and chat stay as they are. Ending cannot be undone; the DM can duplicate the archive into a new draft in the app.
