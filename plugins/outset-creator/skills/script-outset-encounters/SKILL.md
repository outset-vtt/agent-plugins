---
name: script-outset-encounters
description: Prepare and run Outset encounters and table automation through MCP. Use for encounter presets, initiative and turn tracking, encounter scripts and phases, roaming NPCs, roll tables, random encounters, macros, sound cues and "play that sound". Not for scene geometry (build-outset-scenes), monster sheets (manage-outset-monsters), or traps, loot, doors and GM notes (add-outset-traps-loot-and-doors).
---

# Script Outset encounters

This skill prepares what a DM runs at the table (encounter presets, encounter scripts, roll tables, macros, sound cues) and operates what is live (the Active encounter, script phases, roaming actors, cue playback). Everything it authors is private to DMs until a live tool or the DM puts it in front of players.

## Before you start

- Tools: `list_encounter_presets`, `upsert_encounter_preset`, `remove_encounter_preset`, `activate_encounter_preset`, `get_scene_encounter`, `start_scene_encounter`, `advance_scene_encounter_turn`, `set_scene_encounter_entry_state`, `end_scene_encounter`, `list_encounter_scripts`, `get_encounter_script`, `create_encounter_script`, `update_encounter_script`, `remove_encounter_script`, `transition_encounter_script`, `list_roaming_actors`, `update_roaming_actor`, `list_roll_tables`, `get_roll_table`, `upsert_roll_table`, `remove_roll_table`, `roll_table`, `list_campaign_macros`, `get_campaign_macro`, `upsert_campaign_macro`, `remove_campaign_macro`, `list_sfx_cues`, `get_sfx_cue`, `create_sfx_cue`, `update_sfx_cue`, `delete_sfx_cue`, `play_sfx_cue`, `list_audio_perception_profiles`, `create_audio_perception_profile`, `update_audio_perception_profile`, `delete_audio_perception_profile`.
- Scopes: reads need `scenes:read`; every write and live tool needs `scenes:write`. The caller must be a DM of the campaign.
- Lookups from other families: `list_campaign_scenes` and `get_scene` for scene and entity ids, `list_campaign_actors` and `get_actor` (`actors:read`) for actor sheet ids and actor revisions, `list_scene_build_inputs` for Collection item ids, `list_campaign_members` (`gm-notes:read`) for player member ids.
- If the Outset tools are missing, read the `use-outset` skill.

Resolve campaign, scene and target ids from list or get tools. Never guess an id from a name. You choose the ids of things you create (presets, lines, tables, entries, scripts, phases, cues, profiles, macros, drafts). Use short stable strings such as `goblin-ambush`; other records reference them.

## Preparation or live play

| Tool (every `list_` and `get_` tool is safe any time) | What players notice | When to call |
| --- | --- | --- |
| Every `upsert_`, `create_` and `update_` tool except `update_roaming_actor` | Nothing. Private DM content | Preparation, any time |
| Every `remove_` and `delete_` tool | Nothing, but the content is gone | After the user confirms the named item |
| `roll_table` | Nothing. The receipt is private | When the DM asks for a roll |
| `transition_encounter_script` | Nothing. Records the phase and returns its hooks | When the DM says the phase changed |
| `activate_encounter_preset` | Nothing yet. Adds a draft to the scene for the DM to finish | When the DM wants to run that preset |
| `start_scene_encounter` | The tracker opens for everyone and round 1 is announced | Only on the DM's instruction during play |
| `advance_scene_encounter_turn` | The active turn changes for everyone | Only on the DM's instruction during play |
| `set_scene_encounter_entry_state` | The tracker row changes; a defeated token dims on the map | Only on the DM's instruction during play |
| `end_scene_encounter` | Turn tracking stops for everyone | Only on the DM's instruction during play |
| `update_roaming_actor` | The actor's token is placed or moved in a scene | When the DM wants the token moved now |
| `play_sfx_cue` | Sound plays in players' browsers immediately | Only when the DM asks to play it |

Never call a live tool to test prepared content. A turn advance fires rules on actor sheets, and going back does not undo them.

## Prepare an encounter

1. Call `list_encounter_presets`. A preset is a campaign-wide roster with no positions and no rolled initiative.
2. Build the lines. Each line names one source: a token already in a scene (`scene-token`), a persistent sheet (`character`, `collection-npc`), fresh monsters from a Collection item (`collection-monster`), or a tracker row with no creature (`manual-event`).
3. Call `upsert_encounter_preset` with `expectedRevision: 0` to create, or the current `revision` to replace. Send every line; the whole preset is replaced.
4. Re-read with `list_encounter_presets` and report the preset id and revision.

Worked example: a new preset with four monsters from a Collection item, hidden from players until the DM reveals them.

```json
{
  "campaignId": "cmp_8f2a",
  "expectedRevision": 0,
  "operationId": "3f6c1d0e-7a41-4b6e-9a55-2f0c8d1e4b7a",
  "preset": {
    "id": "goblin-ambush",
    "name": "Goblin ambush",
    "defaultAudience": "everyone",
    "separateSurfaceAudiences": false,
    "defaultInitiativeBehavior": "roll",
    "lines": [
      {
        "id": "goblins",
        "name": "Goblin",
        "source": { "kind": "collection-monster", "collectionItemId": "col_goblin", "quantity": 4 },
        "initiativeGrouping": "shared-score",
        "initiativeBehavior": "roll",
        "audienceOverride": "dms"
      }
    ]
  }
}
```

Read [encounters](references/encounters.md) for every preset field, audiences, draft readiness, start failures and the live encounter fields. Read [scripts and roaming](references/scripts-and-roaming.md) before writing an encounter script, changing its phase, or moving a roaming actor.

## Run an encounter

MCP cannot place tokens or resolve initiative for a draft. The DM does that in the app, so the usual split is:

1. `activate_encounter_preset` with a new `draftId` creates the draft in the target scene. A new draft is never ready to start.
2. The DM opens the draft in the app, places tokens, resolves initiative and presses **Begin**. `start_scene_encounter` does the same, but it needs the draft's current revision, and no MCP read returns a draft the DM has edited. A `409` means the draft changed or is not ready.
3. Once the encounter is running, `get_scene_encounter` returns its `revision`, `round`, `currentEntryId` and `entries`. Every live write takes that `revision`. Re-read after each write.
4. `advance_scene_encounter_turn` with `direction: "next"` ends the current turn. `set_scene_encounter_entry_state` corrects one row. `end_scene_encounter` stops tracking and saves an archive only DMs can read; tokens, hit points and conditions stay as they are.

## Tables, macros and sound

Read [tables, macros and sound](references/tables-macros-sound.md) before authoring any of these.

- `upsert_roll_table` creates when `expectedRevision` is omitted and replaces at the exact revision. `roll_table` returns a private receipt and changes nothing else.
- `upsert_campaign_macro` saves a button for the calling DM. MCP cannot run a macro.
- `create_sfx_cue` needs a ready sound effect in the campaign Collection. A cue with no `audience` plays for everyone in its scene; a cue with an `audience` plays only for those players.

## Conflicts and retries

- Writes with an `operationId` take a fresh UUID. Repeating the same id with the same input is a safe retry: a repeated `roll_table` does not roll again and a repeated `play_sfx_cue` does not play again. Changed input needs a new id.
- A stale revision fails with `409`. Reload, redo the change, and use a new `operationId`.
- "is editing the encounter roster" or "could not be opened for editing" means a DM has that roster or preset open in the app. Wait for them to close it.
- A remove fails with `409` while a roll table is used by another table or a script, or a profile is used by a cue. Repoint the reference first.
- `advance_scene_encounter_turn` can stop on a pending character resource choice. Tell the DM, then retry the same call once it is resolved.

## Finish

Re-read what you changed: `list_encounter_presets`, `get_encounter_script`, `get_roll_table`, `get_campaign_macro`, `get_sfx_cue`, or `get_scene_encounter` for live state. Report each item's id and new revision, and every live action you took (encounter started or ended, turns advanced, cues played and to whom, tokens moved). State what is left for the DM to do in the app, such as finishing a draft or acting on a roll result.
