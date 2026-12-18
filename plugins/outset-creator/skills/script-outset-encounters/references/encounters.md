# Encounter presets and their drafts

## Contents

- [The four encounter objects](#the-four-encounter-objects)
- [Preset fields](#preset-fields)
- [From preset to draft](#from-preset-to-draft)

## The four encounter objects

| Object | Scope | Who sees it | MCP tools |
| --- | --- | --- | --- |
| Encounter preset | Campaign | DMs | `list_encounter_presets`, `upsert_encounter_preset`, `remove_encounter_preset` |
| Encounter draft | One scene | DMs | `activate_encounter_preset` or `prepare_scene_encounter_draft` creates it. `list_scene_encounter_drafts` reads it, `prepare_scene_encounter_draft` sets it up, `start_scene_encounter` begins it. See [drafts and starting](drafts-and-starting.md) |
| Active encounter | One scene, at most one | Everyone, filtered by audience | `get_scene_encounter`, `advance_scene_encounter_turn`, `set_scene_encounter_entry_state`, `end_scene_encounter`. See [the Active encounter](active-encounter.md) |
| Encounter archive | One scene | DMs | Created by `end_scene_encounter` |

A scene build's `encounter` section and an adventure package's `encounterPresets` write ordinary presets of `scene-token` lines and create one draft each. The presets show in `list_encounter_presets` and the drafts in `list_scene_encounter_drafts`. Activate a preset again only for another run.

## Preset fields

`upsert_encounter_preset` takes `campaignId`, `expectedRevision`, `operationId` and a complete `preset`. Use `expectedRevision: 0` for a new id; otherwise send the `revision` from `list_encounter_presets`. The saved revision is the expected revision plus one. Line sources are not checked on save, so a wrong id only shows up when the draft is built.

| Field | Values | Meaning |
| --- | --- | --- |
| `id`, `name` | strings up to 240 characters | Your stable id and the display name |
| `defaultAudience` | `everyone`, `owners`, `dms` | Who sees each participant on the map and in the tracker unless a line overrides it |
| `separateSurfaceAudiences` | boolean | When `true`, `mapAudienceOverride` and `trackerAudienceOverride` on a line can differ |
| `defaultInitiativeBehavior` | `roll`, `manual`, `request-owner` | Default for new lines in the app's editor. Every line still sends its own `initiativeBehavior` |
| `lines` | up to 500 | The roster |

Each line:

| Field | Values | Meaning |
| --- | --- | --- |
| `id`, `name` | strings | Stable line id and the row name. A quantity above 1 appends a number to the name |
| `source` | see below | Where the participant comes from |
| `initiativeGrouping` | `individual`, `shared-score` | One score per creature, or one score copied to every creature in the line. Each creature still gets its own turn |
| `groupKey` | optional string | A stored label with no effect on initiative or turns. Omit it |
| `initiativeBehavior` | `roll`, `manual`, `request-owner` | How the score is meant to be obtained: a DM roll, a score the DM types, or a request to the owning player. Every row starts `unresolved`. `rollUnresolvedInitiative` rolls only `roll` rows; the others wait for a score or a named roll |
| `audienceOverride` | optional audience | Overrides `defaultAudience` for this line on both surfaces |
| `mapAudienceOverride`, `trackerAudienceOverride` | optional audience | Per-surface overrides, used with `separateSurfaceAudiences` |

Sources:

| `source.kind` | Fields | Where the ids come from |
| --- | --- | --- |
| `scene-token` | `sceneId`, `entityId` | `get_scene`. The token keeps its position |
| `character` | `actorSheetId` | `list_campaign_actors` |
| `collection-npc` | `collectionItemId`, `actorSheetId` | `list_scene_build_inputs` and `list_campaign_actors` |
| `collection-monster` | `collectionItemId`, `quantity` 1 to 100 | `list_scene_build_inputs` with `kind: "monster"`. Each start creates fresh monster instances |
| `manual-event` | `recurring` | No ids. A tracker row such as "Lair action" |

Audience rules that change what players see:

- `dms` hides the participant from players on the map and in the tracker. Its turn shows to players as a neutral DM turn.
- The map audience is applied to the token when the encounter begins: `dms` hides a token players could see, and `everyone` reveals a token that was hidden. Choose it on purpose for `scene-token` lines.
- `owners` shows it to the sheet's owners and DMs. A participant with no owner cannot use `owners`; the draft will not be ready, and no MCP tool changes a draft's audience.
- `collection-monster` and `manual-event` lines default to `dms` when the line has no `audienceOverride`. Set `audienceOverride: "everyone"` if players should see them from the start.
- Audience is presentation, not secrecy. Do not rely on it to protect a spoiler in a participant name.

Worked example: a wolf pack the players can see from the start, with one player character who rolls their own initiative. The ids come from `list_scene_build_inputs` with `kind: "monster"` and from `list_campaign_actors`:

```json
{
  "campaignId": "<campaignId>",
  "expectedRevision": 0,
  "operationId": "3f6c1d0e-7a41-4b6e-9a55-2f0c8d1e4b7a",
  "preset": {
    "id": "wolf-pack",
    "name": "Wolf pack",
    "defaultAudience": "everyone",
    "separateSurfaceAudiences": false,
    "defaultInitiativeBehavior": "roll",
    "lines": [
      {
        "id": "wolves",
        "name": "Wolf",
        "source": { "kind": "collection-monster", "collectionItemId": "<wolf collectionItemId>", "quantity": 3 },
        "initiativeGrouping": "shared-score",
        "initiativeBehavior": "roll",
        "audienceOverride": "everyone"
      },
      {
        "id": "aria",
        "name": "Aria",
        "source": { "kind": "character", "actorSheetId": "<Aria actorSheetId>" },
        "initiativeGrouping": "individual",
        "initiativeBehavior": "request-owner"
      }
    ]
  }
}
```

Add one `character` line for each player character. Activating this preset gives participants `<draftId>:wolves:1` to `:3` with the one initiative row `<draftId>:wolves:initiative`, and `<draftId>:aria:1` with the row `<draftId>:aria:1:initiative`.

`remove_encounter_preset` takes `presetId`, the exact `expectedRevision` and an `operationId`. Drafts already created from the preset keep their rosters. Check `list_encounter_scripts` and `list_roll_tables` for references to the preset first; a removed preset breaks them.

## From preset to draft

`activate_encounter_preset` creates one draft in one scene:

```json
{
  "campaignId": "<campaignId>",
  "sceneId": "<sceneId>",
  "presetId": "goblin-ambush",
  "draftId": "goblin-ambush-session-4",
  "operationId": "0b9d4c52-6e0f-4f8a-8c3b-71a2f5d9e6c1"
}
```

- `draftId` is yours to choose and must be new. A used id fails with "Encounter draft ID is already in use." Repeating the call with the same `operationId` returns the same draft.
- `name` is optional and defaults to the preset name. If the scene already has a draft with that name, the draft gets a numbered name.
- The result is the draft: `revision` 1, `participants`, and `initiative` rows in state `unresolved`.
- Nothing starts. Players see no change. A `scene-token` participant keeps its token where it stands; other participants need a placement.
- Only the preset's lines join. For extra participants in this run, use `addParticipants` on the draft. Change the preset for future runs only when requested.

Check [encounter prep](encounter-prep.md) before handoff. Use [drafts and starting](drafts-and-starting.md) for requested changes or live play.
