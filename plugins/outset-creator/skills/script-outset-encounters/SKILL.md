---
name: script-outset-encounters
description: Prepare, start and run Outset encounters and table automation through MCP. Use for encounter presets, "set up an ambush", "start the fight", initiative, turns, encounter scripts, roaming NPCs, roll tables, wandering monsters, macros, sound cues and "play that sound". Not for creating the creatures (manage-outset-monsters, manage-outset-characters) or the sound files (generate-outset-assets).
---

# Script Outset encounters

Prepare what a DM runs at the table (encounter presets, encounter scripts, roll tables, macros, sound cues) and operate what is live (the Active encounter, script phases, roaming actors, cue playback). Everything authored here is private to DMs until a live tool or the DM shows it.

## Before you start

- Tools: the encounter preset, draft and Active encounter tools named below, and the list, get, write and remove tools for encounter scripts, roaming actors, roll tables, campaign macros, sound cues and audio perception profiles.
- Scopes: reads need `scenes:read`; writes and live tools need `scenes:write`.
- The user must be a DM of the campaign (`role` is `dm` in `list_campaign_scenes`).
- Lookups: `list_campaign_scenes` for campaign and scene ids, `get_scene` for token ids, positions and `gridLineSpacing`, `list_campaign_actors` (`actors:read`) for character sheet ids, `list_scene_build_inputs` for Collection item ids, `list_campaign_members` (`gm-notes:read`) for player member ids.
- If the Outset tools are missing, read the `use-outset` skill.

You choose the ids of what you create; use short stable strings such as `forest-ambush`.

## Preparation or live play

| Tool | What players notice | When to call |
| --- | --- | --- |
| `upsert_`, `create_` and `update_` tools, except `update_roaming_actor` | Nothing | Preparation |
| `remove_` and `delete_` tools | Nothing, but the content is gone | After the user confirms the named item |
| `roll_table`, `transition_encounter_script` | Nothing. A transition records the phase and runs none of its hooks | When the DM asks |
| `activate_encounter_preset`, `prepare_scene_encounter_draft` | Nothing. Preparing a draft unprepares the scene's other drafts and cancels their pending player rolls | When the DM is about to run it |
| `start_scene_encounter` | The encounter opens for every player at once | Only on the DM's go-ahead for that draft. "Set up the ambush" is not one |
| `advance_scene_encounter_turn`, `set_scene_encounter_entry_state`, `end_scene_encounter`, `update_roaming_actor`, `play_sfx_cue` | The tracker, a token or a sound changes for everyone at once | Only on the DM's instruction |

"Do not start anything" means stop before `start_scene_encounter`. Never test prepared content with a live tool: a turn advance fires rules on actor sheets that going back does not undo.

## Set up and start an encounter

1. Find the scene with `list_campaign_scenes` and its tokens with `get_scene`.
2. Get a draft, the scene setup that `start_scene_encounter` begins.
   - Every creature is a token in this scene: call `prepare_scene_encounter_draft` with a new `draftId`, an `operationId` and the token ids as `entityIds`. The same call can enter scores and roll, because the ids are predictable: participant `<draftId>:participant:<n>` and initiative row `<draftId>:participant:<n>:initiative`, with `n` counting from 1 in `entityIds` order.
   - From a saved preset: find its `id` by name in `list_encounter_presets`, call `activate_encounter_preset` with the `sceneId`, `presetId`, a new `draftId` and an `operationId`, then continue the returned draft with `prepare_scene_encounter_draft` (its `revision` as `expectedRevision`, a new `operationId`, no `entityIds`). Activation adds only the preset's lines: a player character needs a `character` line.
   - A preset written by a scene build or an adventure package already has a draft: find it with `list_scene_encounter_drafts` and continue it.
3. Set initiative in the prepare call:
   - `initiative` enters scores the table rolled, by initiative row id.
   - `rollUnresolvedInitiative: true` rolls the unresolved rows set to roll: every row of a draft made from tokens, player characters included, and the `roll` lines of a preset draft.
   - `rollInitiativeIds` rolls the unresolved rows it names, whatever their setting. For "roll for the goblins" in a draft made from tokens, name only the goblins' rows.
   - "Players roll their own": no MCP tool asks a player to roll. Give their preset lines `initiativeBehavior: "request-owner"`, then ask the DM to request the rolls from the encounter setup in the app and keep it open while players roll. A returned roll waits for review; accept it by sending its `score` in `initiative`.
4. Place participants that have no token here: Collection monsters and every `character` or `collection-npc` line. Send `placements` with world `[x, z]` taken from token or door positions in `get_scene`, at least one `gridLineSpacing` apart. Starting moves a character's token to that spot.
5. Read `ready` and `blockers`. Fix each blocker with another prepare call: the returned `draft.revision` as `expectedRevision`, a new `operationId`, no `entityIds`.
6. Show the DM `ready`, the blockers, the participants with their audiences and the scores. On the DM's go-ahead call `start_scene_encounter` with the `draftId`, the latest `draft.revision` as `expectedRevision` and a new `operationId`.

Worked example: "Set up the bridge ambush with the four goblins and the two player characters on the map, and roll for the goblins." The DM gave the players' scores, 14 and 9:

```json
{
  "campaignId": "<campaignId>",
  "sceneId": "<sceneId>",
  "draftId": "bridge-ambush",
  "name": "Bridge ambush",
  "operationId": "5e1c7a90-4b2d-4f6e-8a13-9c0d2e4f6a81",
  "entityIds": ["goblin-1", "goblin-2", "goblin-3", "goblin-4", "token-aria", "token-bram"],
  "initiative": [
    { "initiativeId": "bridge-ambush:participant:5:initiative", "score": 14 },
    { "initiativeId": "bridge-ambush:participant:6:initiative", "score": 9 }
  ],
  "rollInitiativeIds": [
    "bridge-ambush:participant:1:initiative", "bridge-ambush:participant:2:initiative",
    "bridge-ambush:participant:3:initiative", "bridge-ambush:participant:4:initiative"
  ]
}
```

Without the players' scores, omit `initiative`; their rows stay in `blockers`.

Read [drafts and starting](references/drafts-and-starting.md) for each blocker and start failure, [encounters](references/encounters.md) before writing a preset, [the Active encounter](references/active-encounter.md) before a live write, and [scripts and roaming](references/scripts-and-roaming.md) before writing a script or moving a roaming actor.

## Presets and live play

- `upsert_encounter_preset` saves a reusable roster: `expectedRevision: 0` creates; the `revision` from `list_encounter_presets` replaces the whole preset. Saving ends the calling DM's open editing session on it in the app.
- `get_scene_encounter` returns no `result` until an encounter has begun. Each live write takes its `revision` as `expectedRevision` and a new `operationId`. `direction: "next"` ends the current turn; `end_scene_encounter` stops tracking and leaves tokens, hit points and conditions as they are.

## Tables, macros and sound

Read [tables, macros and sound](references/tables-macros-sound.md) before authoring any of these. No MCP tool runs a macro. A sound cue needs a ready sound effect in the campaign Collection; if there is none, the `generate-outset-assets` skill makes one, which costs credits.

## Conflicts and retries

- Writes with an `operationId` take a fresh UUID. Repeating the same id with the same input is a safe retry and does not roll or play again. Changed input needs a new id.
- `prepare_scene_encounter_draft` is the exception: it is not replay-safe. After a failure call `list_scene_encounter_drafts` and retry with a new `operationId` and the draft's current `revision`, without `entityIds` once the draft exists.
- A message ending in "changed. Refresh and retry.", "Read it and retry." or "revision is stale." means your revision is old. Re-read, redo the change, and use a new `operationId`.
- "<name> is editing this encounter." or "... the encounter roster." means another DM has it open in the app. Wait for them.
- "Resolve the pending character resource update, then retry ..." means a choice is waiting in the app. Tell the DM, then retry.

## Finish

**Verify.** Re-read with `list_encounter_presets`, `list_scene_encounter_drafts` or `get_scene_encounter`.

**Report.** Each item by name with its id, every live action you took (encounter started, turns advanced, encounter ended, cues played and to whom, tokens moved), each draft's `ready` value and open `blockers`, which participants players cannot see, and what is left for the DM.
