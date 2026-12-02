# Encounter presets, drafts and the Active encounter

## Contents

- [The four encounter objects](#the-four-encounter-objects)
- [Preset fields](#preset-fields)
- [From preset to draft](#from-preset-to-draft)
- [The Active encounter](#the-active-encounter)

## The four encounter objects

| Object | Scope | Who sees it | MCP tools |
| --- | --- | --- | --- |
| Encounter preset | Campaign | DMs | `list_encounter_presets`, `upsert_encounter_preset`, `remove_encounter_preset` |
| Encounter draft | One scene | DMs | `activate_encounter_preset` creates it. The DM sets it up and begins it in the app |
| Active encounter | One scene, at most one | Everyone, filtered by audience | `get_scene_encounter`, `advance_scene_encounter_turn`, `set_scene_encounter_entry_state`, `end_scene_encounter` |
| Encounter archive | One scene | DMs | Created by `end_scene_encounter` |

A scene build's `encounter` section and an adventure package's `encounterPresets` write ordinary presets of `scene-token` lines and create one draft each. They show in `list_encounter_presets`. Activate one again only for another run.

## Preset fields

`upsert_encounter_preset` takes `campaignId`, `expectedRevision`, `operationId` and a complete `preset`. Use `expectedRevision: 0` for a new id; otherwise send the `revision` from `list_encounter_presets`. The saved revision is the expected revision plus one. Line sources are not checked on save, so a wrong id only shows up when the draft is built.

| Field | Values | Meaning |
| --- | --- | --- |
| `id`, `name` | strings up to 240 characters | Your stable id and the display name |
| `defaultAudience` | `everyone`, `owners`, `dms` | Who sees each participant on the map and in the tracker unless a line overrides it |
| `separateSurfaceAudiences` | boolean | When `true`, `mapAudienceOverride` and `trackerAudienceOverride` on a line can differ |
| `defaultInitiativeBehavior` | `roll`, `manual`, `request-owner` | Default for new lines in the app's editor |
| `lines` | up to 500 | The roster |

Each line:

| Field | Values | Meaning |
| --- | --- | --- |
| `id`, `name` | strings | Stable line id and the row name. A quantity above 1 appends a number to the name |
| `source` | see below | Where the participant comes from |
| `initiativeGrouping` | `individual`, `shared-score` | One score per creature, or one score copied to every creature in the line. Each creature still gets its own turn |
| `groupKey` | optional string | A stored label with no effect on initiative or turns. Omit it |
| `initiativeBehavior` | `roll`, `manual`, `request-owner` | How the score is meant to be obtained: a DM roll, a score the DM types, or a request to the owning player. The DM resolves it during setup |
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
- `owners` shows it to the sheet's owners and DMs. A participant with no owner cannot use `owners`; the draft will not be ready.
- `collection-monster` and `manual-event` lines default to `dms` when the line has no `audienceOverride`. Set `audienceOverride: "everyone"` if players should see them from the start.
- Audience is presentation, not secrecy. Do not rely on it to protect a spoiler in a participant name.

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
- The result is the draft: `revision` 1, `participants`, `initiative` rows in state `unresolved`, and a `readiness` object with `placement`, `initiative`, `review`, `orderedTurns` and `audience` flags. `placement`, `initiative` and `orderedTurns` are always `false` on a new draft.
- Nothing starts. Players see no change. A `scene-token` participant keeps its token where it stands; other participants have no token yet.

A draft is ready when the DM has opened it for setup in the app, every non-event participant has a valid placement, every initiative row has a score, no player answer is waiting for review, and every `owners` audience has an owner. No MCP tool opens a draft for setup, places its tokens, rolls or enters initiative, or reads a draft back. Tell the DM to open the Encounter panel, choose **Manage saved**, pick the draft under **Encounter draft** (which opens it for setup), place any tokens it asks for, roll or enter each score and press **Begin**. **Manage saved** shows only while the scene has no Active encounter.

`start_scene_encounter` takes `sceneId`, `draftId`, the draft's current `expectedRevision` and an `operationId`. It cannot begin a draft that only MCP has touched. Its failures:

| Message | Cause |
| --- | --- |
| "End the Active encounter before beginning another." | The scene already has an Active encounter |
| "Encounter draft changed. Refresh and retry." | The revision is stale, usually because the DM edited the draft in the app |
| "Resolve placement, initiative review, order, and audience issues before Begin." | A `readiness` flag is false. Always the case for a draft the DM has not set up |
| "Activate this draft and review placement before Begin." | The DM has not opened this draft for setup in the app |

The DM's setup changes the draft revision and no MCP read returns it, so the DM presses **Begin**. Then continue with the live tools below.

## The Active encounter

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
