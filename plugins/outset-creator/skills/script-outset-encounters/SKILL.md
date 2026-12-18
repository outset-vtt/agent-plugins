---
name: script-outset-encounters
description: Prepare, start and run Outset encounters and table automation through MCP. Use for encounter presets, "set up an ambush", "start the fight", initiative, turns, encounter scripts, roaming NPCs, roll tables, wandering monsters, macros, sound cues and "play that sound". Not for creating the creatures (manage-outset-monsters, manage-outset-characters) or the sound files (generate-outset-assets).
---

# Script Outset encounters

Prepare what a DM runs at the table (encounter presets, encounter scripts, roll tables, macros, sound cues) and operate what is live (the Active encounter, script phases, roaming actors, cue playback). Read [encounter prep](references/encounter-prep.md) for a reusable setup. Initiative requests are visible to players even before combat starts.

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
| `activate_encounter_preset` | Nothing. Creates a private draft | For a new run of a saved preset |
| `prepare_scene_encounter_draft` | `requestInitiativeIds` prompts players immediately. Preparing placement can cancel pending requests on other drafts in the scene | For the requested setup or initiative action |
| `start_scene_encounter` | The encounter opens for every player at once | Only on the DM's go-ahead for that draft. "Set up the ambush" is not one |
| `advance_scene_encounter_turn`, `set_scene_encounter_entry_state`, `end_scene_encounter`, `update_roaming_actor`, `play_sfx_cue` | The tracker, a token or a sound changes for everyone at once | Only on the DM's instruction |

Never test prepared content with a live tool. Advancing a turn fires rules on actor sheets that going back does not undo.

## Set up an encounter

1. Find the scene with `list_campaign_scenes`, its tokens with `get_scene` and existing drafts with `list_scene_encounter_drafts`. Check for pending requests before changing placement.
2. Choose the setup the DM asked for.
   - For a reusable roster, save a [preset](references/encounters.md). Stop there unless the DM needs a scene draft too.
   - A scene build or adventure package already creates a draft for each preset it writes. Inspect it before making changes. Only call `activate_encounter_preset` for a new run, using the `sceneId`, `presetId`, a fresh `draftId` and an `operationId`.
   - For tokens on the map, call `prepare_scene_encounter_draft` with a new `draftId`, an `operationId` and the token ids as `entityIds`. Omit all scoring, rolling and request fields for prep.
3. For changes to an existing draft use its latest `revision` as `expectedRevision`, a fresh `operationId` and no `entityIds`. See [draft fields](references/drafts-and-starting.md) for adding participants and placing them. Allow one `gridLineSpacing` between positions and confirm any cross-scene move with the DM.
4. Check the [saved setup](references/encounter-prep.md). For prep alone, report remaining table steps and stop. A draft can have initiative blockers until play.

## When the DM asks for initiative or combat

- Enter supplied results in `initiative`. To roll for named creatures use only their unresolved `rollInitiativeIds`. Use `rollUnresolvedInitiative: true` only when the DM wants every eligible row rolled, including heroes in a token draft.
- “Players roll their own” leaves their scores open. To prompt them now, the DM must ask for requests. Use `requestInitiativeIds` for those rows. Read the draft again for results. Use `acceptInitiativeIds` when asked to accept them.
- Before starting, check `ready` and [blockers](references/drafts-and-starting.md#blockers). Show the DM the participants, audiences, scores and any remaining decisions. Only start on the DM's go-ahead for that ready draft. Use `start_scene_encounter` with its `draftId`, latest `draft.revision` as `expectedRevision` and a new `operationId`.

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

**Report.** Each item by name with its id, every live action you took (initiative prompts and recipients, combat, cues and listeners, token moves), each draft's `ready` value and open `blockers`, which participants players cannot see, and what is left for the DM.
