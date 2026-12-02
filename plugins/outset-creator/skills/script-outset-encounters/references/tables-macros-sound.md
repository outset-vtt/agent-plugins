# Roll tables, macros and sound

## Contents

- [Roll tables](#roll-tables)
- [Rolling](#rolling)
- [Campaign macros](#campaign-macros)
- [Sound cues](#sound-cues)
- [Audio perception profiles](#audio-perception-profiles)

## Roll tables

A roll table is a private, weighted list of results. `upsert_roll_table` sends the whole table:

- Omit `expectedRevision` to create. An existing id fails with "Roll table ID already exists."
- Send the exact current `revision` to replace the table with the same `id`.

| Field | Meaning |
| --- | --- |
| `table.id`, `table.name` | Stable id and display name |
| `table.description` | Required string. May be empty |
| `table.hidden` | `true` makes it a secret table: its results can never be shared to chat, and a player asked to roll on it sees "Secret table" instead of the name |
| `table.entries[]` | 1 to 1,000 entries with unique `id`, an integer `weight` of 1 or more, and one `result` |

The server computes the die from the weights and returns it as `formula`: one die whose size is the sum of the weights. Weights 3, 2 and 1 give `1d6`, with the first entry on 1 to 3; six entries of weight 1 are a plain d6. Do not send a formula.

Result kinds:

| `result.kind` | Fields | Notes |
| --- | --- | --- |
| `text` | `text` | Must not be empty |
| `note` | `noteId` | A private spatial GM note that exists |
| `encounterPreset` | `presetId`, `targetSceneId` | Both must exist |
| `creaturePlacement` | `actorSheetId`, `sceneId`, `entityId`, `worldPosition`, optional `rotation`, `elevationLevel` | A persistent actor and a `world-v1` position |
| `lootBundle` | `name`, `entries[]` | Each entry is a `compendiumItem`, `currency` or `progressionItem` line with a `fixed` or `dice` `quantity` |
| `nestedTable` | `tableId` | Another table that exists. Cycles are rejected |

A missing reference fails the save, for example "Roll table encounter preset reference not found." Create referenced presets, notes and nested tables first.

A `lootBundle` line of kind `compendiumItem` needs the complete item `snapshot` and its `contentHash` copied from `get_inventory_compendium_entry`; never write a snapshot by hand. The `add-outset-traps-loot-and-doors` skill covers those reads and the `loot:read` scope.

Worked example, a random encounter table with a nested weather table created beforehand:

```json
{
  "campaignId": "<campaignId>",
  "table": {
    "id": "old-road-encounters",
    "name": "Old Road encounters",
    "description": "Roll once per day of travel.",
    "hidden": false,
    "entries": [
      { "id": "quiet", "weight": 3, "result": { "kind": "text", "text": "Nothing but crows and wheel ruts." } },
      { "id": "goblins", "weight": 2, "result": { "kind": "encounterPreset", "presetId": "goblin-ambush", "targetSceneId": "<sceneId>" } },
      { "id": "weather", "weight": 1, "result": { "kind": "nestedTable", "tableId": "road-weather" } }
    ]
  }
}
```

`remove_roll_table` needs the exact revision and fails while another roll table or an encounter script references the table.

## Rolling

`roll_table` takes `tableId`, the table's current `expectedRevision` and a fresh `operationId`:

```json
{
  "campaignId": "<campaignId>",
  "tableId": "old-road-encounters",
  "operationId": "e4a7c2d9-3b18-4f60-9d2e-5c1a8b7f0e36",
  "expectedRevision": 1
}
```

The receipt contains:

| Field | Meaning |
| --- | --- |
| `formula` | The dice rolled, including nested tables |
| `steps[]` | One per table visited: `tableId`, `formula`, `roll`, `entryId` |
| `selectedResult` | The stored result that was picked |
| `resolvedResult` | The final result with the exact note, preset, actor or loot it refers to. Loot dice are rolled once here |

Rules that matter:

- A roll does not post to chat, reveal a note, create an encounter draft, place a creature or grant loot. The receipt also appears in the DM's roll history in the app, where the DM can share it or apply it.
- To act on a result yourself, use the matching tool with the DM's instruction: `activate_encounter_preset` for an `encounterPreset` result, `update_roaming_actor` for a `creaturePlacement` result. Loot bundles can only be turned into loot by the DM in the app.
- Repeating the same `operationId` returns the same receipt.
- A table with a broken reference fails to roll. Fix the table with `upsert_roll_table`, then roll at the new revision.
- Report the die result and the outcome to the DM. Players have not seen it.

## Campaign macros

A macro is a button the calling DM sees in the app. It is bound to one actor sheet and holds a command of one or more lines. The DM runs it in the app; no MCP tool runs a macro. The macro tools only see macros owned by the calling DM.

`upsert_campaign_macro` fields:

| Field | Meaning |
| --- | --- |
| `macroId` | Your stable id |
| `actorSheetId` | Required when creating; must be an actor sheet in the campaign. Omit on update to keep the current binding |
| `expectedRevision` | Omit to create. Send the exact `revision` to update. Sending one for a new id fails |
| `title` | Up to 80 characters. Longer titles are cut |
| `icon` | `placeholder`, `sword`, `shield`, `heart`, `sparkles`, `crosshair`, `flame` or `zap` |
| `command` | Up to 4,000 characters |

Command lines run top to bottom as if the DM typed each into chat as the bound actor:

- A plain line posts a chat message.
- `/roll` followed by dice notation rolls, for example `/roll 2d6+3`.
- `/action <systemId> <actorType> <actionId>` runs one of the rules system's actions for the bound actor, for example `/action dnd-srd-5-2-1 monster initiative`. All three must match the bound sheet's `rules.systemId`, its `rules.actorType` and an action the rules system defines for that actor type; `get_monster_authoring_context` (`monsters:read`) lists the system's actions under `rules.actions`. Use `/roll` when you are not sure an action id exists.

The whole command is checked when the DM runs it, not when you save it. One invalid line stops the macro before anything is posted. Updates never change the button color the DM chose.

```json
{
  "campaignId": "<campaignId>",
  "macroId": "boss-taunt",
  "actorSheetId": "<goblin boss actorSheetId>",
  "title": "Boss taunt",
  "icon": "flame",
  "command": "You dare walk my road?\n/roll 1d20+4"
}
```

## Sound cues

A cue plays one sound effect from the campaign Collection in one scene. Cues are private; players only hear the sound.

`create_sfx_cue` fields:

| Field | Meaning |
| --- | --- |
| `id`, `sceneId`, `name` | Stable id, the scene (not archived) and a name up to 120 characters |
| `assetId` | A ready sound effect in the campaign Collection. Either the Collection item id or its asset id is accepted |
| `volume` | Required, 0 to 1 |
| `playbackMode` | `sfx` (default) plays once. `ambient` keeps playing for its duration |
| `durationSeconds` | 1 to 86,400. Used for targeted and ambient playback. Defaults to 30 for `sfx` and 3,600 for `ambient` |
| `audience` | Optional. Omit for the whole scene |

To find the sound, call `list_scene_build_inputs` with `query: "sfx"`. It lists the calling DM's ready Collection items; a sound effect has the tags `audio` and `sfx` in `entityDefaults.tags`. Use the item's `id`. Music and atmosphere items are tagged with their own kind.

If the asset is missing, not ready or not audio, the call fails with "SFX cue requires a ready SFX Collection item." Generating or uploading a sound and adding it to the campaign belongs to the `generate-outset-assets` skill and can cost credits; ask the user first.

Who hears a cue when `play_sfx_cue` is called:

| Cue settings | Recipients |
| --- | --- |
| No `audience`, `sfx` mode | Everyone who has the cue's scene open, DMs included |
| No `audience`, `ambient` mode | Every player in the campaign, in any scene. DMs do not hear it |
| `audience.kind: "members"` | The listed `memberIds`. Each must be a current player |
| `audience.kind: "controlledActors"` | The players who own the listed `actorSheetIds` |
| `audience.kind: "perceptionProfile"` | The players resolved from the profile `profileId` |

A targeted cue with no current player to deliver to fails with "Targeted audio audience has no current campaign players." Recipients of a targeted cue can see the cue's name if their browser cannot play audio, so keep spoilers out of cue names.

Create a cue only the scout's player hears:

```json
{
  "campaignId": "<campaignId>",
  "id": "distant-horn",
  "sceneId": "<sceneId>",
  "name": "Distant horn",
  "assetId": "<horn collectionItemId>",
  "volume": 0.6,
  "audience": { "kind": "controlledActors", "actorSheetIds": ["<Ilya actorSheetId>"] }
}
```

Play it when the DM says so:

```json
{
  "campaignId": "<campaignId>",
  "cueId": "distant-horn",
  "operationId": "7c0e5b2f-9a43-4d18-8e6b-2f4d1a9c3b70"
}
```

The receipt has `playedAt` and, for targeted or ambient playback, `recipientMemberIds`. Report those names to the DM. A played cue cannot be recalled. To play it again, use a new `operationId`; reusing one returns the old receipt and plays nothing.

`update_sfx_cue` takes `cueId`, the exact `expectedRevision` and a `patch` with any of `name`, `assetId`, `volume`, `playbackMode`, `durationSeconds`, `audience`. `delete_sfx_cue` takes the exact revision.

## Audio perception profiles

A profile is a saved audience: a named set of player `memberIds` and `actorSheetIds`. At play time it resolves to those players plus the players who own those actors, so it follows ownership changes.

- `create_audio_perception_profile` needs `id`, `name`, `memberIds` and `actorSheetIds`. Both arrays are required; either can be empty, but not both. Member ids must be current players (from `list_campaign_members`); a DM's member id is rejected.
- `update_audio_perception_profile` takes the exact `expectedRevision` and a `patch` that must include all three of `name`, `memberIds` and `actorSheetIds`.
- `delete_audio_perception_profile` fails with "Audio perception profile is still used by a cue." until every cue that references it is updated or deleted.

```json
{
  "campaignId": "<campaignId>",
  "id": "keen-ears",
  "name": "Keen ears",
  "memberIds": [],
  "actorSheetIds": ["<Ilya actorSheetId>", "<Tam actorSheetId>"]
}
```
