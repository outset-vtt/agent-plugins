---
name: track-outset-campaign-state
description: Create and update private DM campaign trackers in Outset. Use for quest progress, faction clocks, story flags, counters, promises, "record what happened", "advance the clock", tracker history, and writing a tracker file. Not for building the adventure itself (use prepare-outset-adventures) or opening doors, springing traps and other live scene state (use add-outset-traps-loot-and-doors).
---

# Track Outset campaign state

A campaign tracker is a record, private to the campaign's DMs, of what happened: quest outcomes, faction clocks, flags, counters and tables of promises or clues. Each tracker (the tools call it a module) is one Markdown source that declares fields, computed conditions and guarded actions, plus the current values of those fields.

## Before you start

- Tools: `list_campaign_scenes`, `get_authoring_payload_schema`, `list_campaign_trackers`, `get_campaign_tracker`, `preview_campaign_tracker`, `save_campaign_tracker`, `update_campaign_tracker_state`, `preview_campaign_tracker_action`, `apply_campaign_tracker_action`, `get_campaign_tracker_history`, `archive_campaign_tracker`.
- Scopes: `scenes:read` for list, get, both previews and history. `scenes:write` for save, state updates, applying actions and archive.
- The user must be a DM of the campaign (`role` is `dm` in `list_campaign_scenes`).
- If the Outset tools are missing, read the `use-outset` skill.

Five tools take `campaignId` plus a `request` object whose strict schema is not in the tool listing. Call `get_authoring_payload_schema` with `contract: "campaignTracker"` once to load the `preview`, `save`, `updateState`, `previewAction` and `applyAction` schemas. Unknown properties are rejected. Every `moduleId`, `operationId` and `rowId` is a UUID v4 that you generate.

## What a tracker holds

- **Fields** hold recorded facts: boolean, number, text, enum, reference or table. Any value can be `null`, meaning not recorded, which differs from false, zero or empty text.
- **Computed values** are expressions over fields, evaluated at read time and never stored.
- **Actions** are named changes with inputs and an optional `when` guard. An action runs only when its guard is true. A guard over a value that is not recorded is unknown, which also blocks it.
- **Revisions.** Each tracker has a `definitionRevision` (the source) and a `stateRevision` (the values). Writes cite both.

Record narrative facts only. A tracker never changes hit points, inventory, tokens or scenes.

## Which tool for which job

| Job | Tool |
| --- | --- |
| Read source, values, computed values and which actions are available | `get_campaign_tracker` |
| Check a source for errors and see it rendered | `preview_campaign_tracker` |
| Create a tracker or replace its source | `save_campaign_tracker` |
| Set a field or edit table rows directly | `update_campaign_tracker_state` |
| Check whether an action can run and what it would change | `preview_campaign_tracker_action` |
| Run an action | `apply_campaign_tracker_action` |
| Read receipts or recover a lost response | `get_campaign_tracker_history` |
| List trackers; hide or restore one | `list_campaign_trackers`; `archive_campaign_tracker` |

## Create a tracker

1. Resolve `campaignId` with `list_campaign_scenes`. Call `list_campaign_trackers` to see whether a suitable tracker exists.
2. Write the source: YAML frontmatter that declares the fields and actions, then a Markdown body the DM reads. The example below is complete. Read [the tracker format](references/tracker-format.md) for every key, and [the worked tracker](references/worked-tracker.md) for tables, references and computed values.
3. Choose the install mode. `fresh` applies each field's `default` and suits a new tracker. `existing` starts every value not recorded and accepts a `seed` of known values; use it to record a campaign already under way.
4. Call `preview_campaign_tracker` with `request: { "source": "...", "install": { "mode": "fresh" } }`. If `ok` is false, fix each entry in `diagnostics` and preview again. If `ok` is true, show the user `rendered.text`.
5. Call `save_campaign_tracker` with a new `moduleId`, a new `operationId`, `expectedDefinitionRevision: 0`, `expectedStateRevision: 0`, the `source` and the `install`.
6. Keep `moduleId`. Read `definition.definitionRevision` and `state.stateRevision` from the result.

A source with a clock, a flag and an action that runs only while the ritual is not stopped:

```yaml
---
kind: campaign-tracker
schemaVersion: 1
key: cult_ritual
title: The cult's ritual
fields:
  ritual_clock: { type: number, label: Ritual clock, integer: true, min: 0, max: 6, default: 0 }
  ritual_stopped: { type: boolean, label: Ritual stopped, default: false }
actions:
  ritual_advances:
    label: Ritual advances
    when: { eq: [{ field: ritual_stopped }, false] }
    effects:
      - { increment: { field: ritual_clock, by: 1 } }
---
Ritual clock: **{{state.ritual_clock}}** of 6.
```

Send it as one string in `source`:

```json
{
  "campaignId": "<campaignId>",
  "request": {
    "moduleId": "3b1f6c1e-8a55-4c0e-9d7a-2f4f0b6a9c10",
    "operationId": "a0c7e2d4-51b3-4e8f-8c66-0d9e7b1a2f33",
    "source": "---\nkind: campaign-tracker\nschemaVersion: 1\nkey: cult_ritual\n...",
    "expectedDefinitionRevision": 0,
    "expectedStateRevision": 0,
    "install": { "mode": "fresh" }
  }
}
```

## Record what happened

1. Call `get_campaign_tracker`. Read both revisions, `state.values`, `computed` and `actions` (each entry has `available` and `reasons`).
2. If an action fits the event, prefer it over a direct edit. Call `preview_campaign_tracker_action` with `moduleId`, `actionId`, `inputs` and one new UUID v4 in `rowIds` for each row the action appends. Check `preview.ok` and show `preview.changes`.
3. Call `apply_campaign_tracker_action` with the same `actionId`, `inputs` and `rowIds`, a new `operationId`, both revisions from the preview and a short `reason`. The server evaluates the guard again at apply time.
4. For a fact with no action, call `update_campaign_tracker_state` with `edits` (`set`, `appendRow`, `updateRow`, `removeRow`), both revisions and a `reason`.
5. Each successful write returns the new `state` and a `receipt`. Use the returned `state.stateRevision` for the next write.

Read [requests and recovery](references/requests-and-recovery.md) for worked payloads, value shapes, source replacement, import and archive.

## Change the source later

Call `preview_campaign_tracker` with the new `source` and the `moduleId`. Label and layout edits keep every value. A change that would lose a recorded value needs a choice per field, listed in `migration.required`. Show those to the user, because `discard` deletes recorded values. Then save with both current revisions, no `install`, and the reviewed `migration` (steps in requests and recovery).

## Failures

A failed call returns a message only. Preview first: previews return the detail a failed write does not (`diagnostics` with line numbers for a source, `preview.error` for an action).

| Message says | Meaning | Do this |
| --- | --- | --- |
| The tracker changed since this revision was read | Another DM or agent wrote first | Call `get_campaign_tracker`, redo the change on the current values, use a new `operationId` |
| The action's requirements are not met | The guard is false | Report the preview's reasons. Do not force the change with a direct edit unless the user asks |
| The resulting state is not valid | The change breaks a field's `min`, `max` or type, such as a full clock | Report it. Nothing was written |
| The requirements depend on values that are not recorded | The guard is unknown | Record the missing fact first, then retry |

If a write response is lost, repeat the identical request, or call `get_campaign_tracker_history` with its `operationId` to fetch the receipt.

## What stays private

Only current DMs of the campaign can read sources, values, previews, history and snapshots. Players never see tracker content. One path leaves the campaign: publishing it as a Marketplace adventure ships the source of every tracker that is not archived to buyers, who start with fresh values. Archive a tracker the user does not want to sell. Do not copy tracker content into handouts, shared notes or chat unless the user asks.

## Finish

**Verify.** Call `get_campaign_tracker` with `render: true` and confirm the values match what you wrote.

**Report.** The tracker title and `moduleId`, each change with its before and after value, the reason recorded, and any action that is still blocked with its reasons.
