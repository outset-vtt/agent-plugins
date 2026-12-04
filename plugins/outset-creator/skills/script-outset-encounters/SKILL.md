---
name: script-outset-encounters
description: Prepare, start and run Outset encounters and table automation through MCP. Use for encounter presets, "set up an ambush", "start the fight", initiative, turns, encounter scripts, roaming NPCs, roll tables, wandering monsters, macros, sound cues and "play that sound". Not for creating the creatures (manage-outset-monsters, manage-outset-characters) or the sound files (generate-outset-assets).
---

# Script Outset encounters

Prepare what a DM runs at the table (encounter presets, encounter scripts, roll tables, macros, sound cues) and operate what is live (the Active encounter, script phases, roaming actors, cue playback). Everything authored here is private to DMs until a live tool or the DM shows it.
## Before you start

- Tools: encounter presets (`list_encounter_presets`, `upsert_encounter_preset`, `remove_encounter_preset`, `activate_encounter_preset`), encounter drafts (`list_scene_encounter_drafts`, `prepare_scene_encounter_draft`, `start_scene_encounter`), the Active encounter (`get_scene_encounter`, `advance_scene_encounter_turn`, `set_scene_encounter_entry_state`, `end_scene_encounter`), and the list, get, write and remove tools for encounter scripts, roaming actors, roll tables, campaign macros, sound cues and audio perception profiles.
- Scopes: reads need `scenes:read`; writes and live tools need `scenes:write`.
- The user must be a DM of the campaign (`role` is `dm` in `list_campaign_scenes`).
- Lookups: `list_campaign_scenes` and `get_scene` for scene and token ids, `list_campaign_actors` and `get_actor` (`actors:read`) for actor sheet ids and revisions, `list_scene_build_inputs` for Collection item ids, `list_campaign_members` (`gm-notes:read`) for player member ids.
- If the Outset tools are missing, read the `use-outset` skill.

You choose the ids of what you create; use short stable strings such as `forest-ambush`.

## Preparation or live play

| Tool | What players notice | When to call |
| --- | --- | --- |
| `upsert_`, `create_` and `update_` tools, except `update_roaming_actor` | Nothing | Preparation |
| `remove_` and `delete_` tools | Nothing, but the content is gone | After the user confirms the named item |
| `roll_table` | Nothing. The receipt is private | When the DM asks for a roll |
| `transition_encounter_script` | Nothing. It records the phase and runs none of its hooks | When the DM says the phase changed |
| `activate_encounter_preset`, `prepare_scene_encounter_draft` | Nothing. Preparing cancels pending player initiative requests on the scene's other drafts | When the DM is about to run it |
| `start_scene_encounter` | The encounter opens for every player at once | Only on the DM's go-ahead for that draft. "Set up the ambush" is not one |
| `advance_scene_encounter_turn`, `set_scene_encounter_entry_state`, `end_scene_encounter` | The tracker changes for everyone | Only on the DM's instruction during play |
| `update_roaming_actor` | The actor's token appears or moves on the map | When the DM wants it moved now |
| `play_sfx_cue` | Sound plays in listeners' browsers at once | Only when the DM asks |

"Do not start anything" means stop after the first row. Never call a live tool to test prepared content: a turn advance fires rules on actor sheets, and going back does not undo them.

## Prepare an encounter

1. Find the scene with `list_campaign_scenes` and the tokens with `get_scene`.
2. Build the lines. Each has one source: a token already in a scene (`scene-token`), a persistent sheet (`character`, `collection-npc`), fresh monsters from a Collection item (`collection-monster`, with a `quantity`), or a tracker row with no creature (`manual-event`).
3. Call `upsert_encounter_preset` with `expectedRevision: 0` to create, or the current `revision` from `list_encounter_presets` to replace. Send every line; the whole preset is replaced.
4. Re-read with `list_encounter_presets`.

Worked example: an ambush by bandit tokens already in the scene. `audienceOverride: "dms"` keeps them out of the players' tracker and, when the encounter begins, hides their tokens from players on the map.

```json
{
  "campaignId": "<campaignId>",
  "expectedRevision": 0,
  "operationId": "3f6c1d0e-7a41-4b6e-9a55-2f0c8d1e4b7a",
  "preset": {
    "id": "forest-ambush",
    "name": "Forest road ambush",
    "defaultAudience": "everyone",
    "separateSurfaceAudiences": false,
    "defaultInitiativeBehavior": "roll",
    "lines": [
      {
        "id": "bandit-1",
        "name": "Bandit 1",
        "source": { "kind": "scene-token", "sceneId": "<sceneId>", "entityId": "bandit-1" },
        "initiativeGrouping": "individual",
        "initiativeBehavior": "roll",
        "audienceOverride": "dms"
      }
    ]
  }
}
```

Add a `character` line for each player character.

Read [encounters](references/encounters.md) for preset fields and audiences, [drafts and starting](references/drafts-and-starting.md) for every prepare field, blockers and start failures, and [the Active encounter](references/active-encounter.md) before a live write. Read [scripts and roaming](references/scripts-and-roaming.md) before writing an encounter script, changing its phase, or moving a roaming actor.

## Start and run an encounter

1. Get a draft. From tokens on the map: `prepare_scene_encounter_draft` with a new `draftId`, an `operationId` and token ids from `get_scene` as `entityIds`; a token hidden on the map joins as DMs only. From a preset: `activate_encounter_preset` with the `sceneId`, `presetId`, a new `draftId` and an `operationId`, then prepare that `draftId` with the draft's `revision` as `expectedRevision`. A preset from a scene build or an adventure package already has a draft; find it with `list_scene_encounter_drafts`.
2. In the prepare call, `rollUnresolvedInitiative: true` rolls the unresolved rows set to roll (every row of a token draft; `roll` lines of a preset); `initiative` enters scores the table rolled; `rollInitiativeIds` rolls named rows whatever their setting; `placements` positions participants with no token.
3. Read `ready` and `blockers`. Fix each blocker with another prepare call: the returned `draft.revision` as `expectedRevision`, a new `operationId`, no `entityIds`.
4. Show the DM `ready`, every blocker, the participants and their scores. Starting is a live-table action: every player sees the encounter open at once. On the DM's go-ahead call `start_scene_encounter` with the `draftId`, the latest `draft.revision` as `expectedRevision` and a new `operationId`.
5. `get_scene_encounter` returns no `result` until an encounter has begun.
6. Every live write takes its `revision` as `expectedRevision` and a new `operationId`. Re-read after each write.
7. `advance_scene_encounter_turn` with `direction: "next"` ends the current turn. `end_scene_encounter` stops tracking; tokens, hit points and conditions stay as they are.

## Tables, macros and sound

Read [tables, macros and sound](references/tables-macros-sound.md) before authoring any of these.

- Roll tables: the die is the sum of the entry weights. `roll_table` returns a private receipt and changes nothing else.
- Macros: `upsert_campaign_macro` saves a button for the calling DM. MCP cannot run a macro.
- Sound cues: `create_sfx_cue` needs a ready sound effect in the campaign Collection. Find one with `list_scene_build_inputs` and `query: "sfx"`; if there is none, the `generate-outset-assets` skill makes one, which costs credits. A cue with no `audience` plays for everyone in its scene.

## Conflicts and retries

- Writes with an `operationId` take a fresh UUID. Repeating the same id with the same input is a safe retry and does not roll or play again. Changed input needs a new id.
- `prepare_scene_encounter_draft` is the exception. After a failure call `list_scene_encounter_drafts` and retry with a new `operationId` and the current `revision`.
- A message ending in "changed. Refresh and retry." or "revision is stale." means your revision is old. Re-read, redo the change, and use a new `operationId`.
- "<name> is editing this encounter." or "<name> is editing the encounter roster." means another DM has it open in the app. Wait for them.
- Ask the user to close a preset in the app before you save it. Saving a preset the calling DM has open ends their editing session.
- "Resolve the pending character resource update, then retry this encounter command." means a choice is waiting in the app. Tell the DM, then retry.

## Finish

**Verify.** Re-read what you changed with its list or get tool: `list_scene_encounter_drafts` for a draft, `get_scene_encounter` for live state.

**Report.** Each item by name with its id, every live action you took (encounter started, turns advanced, encounter ended, cues played and to whom, tokens moved), each draft's `ready` value and open `blockers`, and what is left for the DM.
