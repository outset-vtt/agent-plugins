# Requests and recovery

Read this when you build a `request` payload, replace a source, import or export a tracker, or recover after a lost response. Examples use the tracker in [the worked tracker](worked-tracker.md).

## Contents

- Rules for every write
- Value shapes
- Preview a source
- Update state directly
- Preview and apply an action
- Replace the source
- Export and import
- History and receipts
- Archive and restore

## Rules for every write

- `moduleId`, `operationId` and every `rowId` are UUID version 4 values that you generate.
- Each write takes a new `operationId`. Repeating the same `operationId` with the same input returns the original receipt with `replayed: true` and writes nothing. Changed input needs a new `operationId`.
- Each write cites `expectedDefinitionRevision` and `expectedStateRevision` from your last read. If either is out of date the write fails and nothing changes. Reload and redo the change on the current values.
- A successful write returns `definition`, `state`, `receipt` and `replayed`. The next write uses `state.stateRevision` from that result.
- `reason` is optional free text, up to 2,000 characters. Always send one; it is what the DM reads in history.
- `evidence` is an optional reference value pointing at the scene, document, note or actor that supports the change.

## Value shapes

| Field type | JSON value |
| --- | --- |
| boolean | `true`, `false` |
| number | A finite number |
| text | A string |
| enum | The option `value` string, not its label |
| reference | `{ "kind": "actor", "id": "<id>" }`. `kind` is `scene`, `document`, `note`, `actor` or `interaction`. A document reference can add `section` |
| table | `[ { "rowId": "<UUID>", "cells": { "<column id>": <scalar> } } ]` |
| any of them | `null` means not recorded |

A reference you introduce must resolve in the campaign. Take scene ids from `list_campaign_scenes` and other ids from the list tool of the skill that owns them.

## Preview a source

`preview_campaign_tracker` never writes. Its `request` takes `source` and one way to choose values. If you send more than one, `values` wins over `moduleId`, and `moduleId` wins over `install`. With none, every value is not recorded.

| You send | Renders against | `valuesSource` |
| --- | --- | --- |
| `moduleId` (without `values`) | The saved tracker's current values, and returns `migration` | `current` |
| `values` | Sample values you supply | `sample` |
| `install` | What a new tracker would start with | `install` |

A result with `ok: false` has only `diagnostics`. A result with `ok: true` has `schema`, `values`, `computed`, `actions`, `rendered` (`blocks` and `text`) and `unresolvedReferences`.

Use sample values to show the user how the record reads in a later state:

```json
{
  "campaignId": "<campaignId>",
  "request": {
    "source": "---\nkind: campaign-tracker\n...",
    "values": { "cult_alarm": 4, "miller_fate": "rescued", "ledger_found": true }
  }
}
```

## Update state directly

`update_campaign_tracker_state` applies 1 to 32 edits as one change. If any edit is invalid, none is written.

```json
{
  "campaignId": "<campaignId>",
  "request": {
    "moduleId": "3b1f6c1e-8a55-4c0e-9d7a-2f4f0b6a9c10",
    "operationId": "c5a1b7f0-2d64-4a39-b1e8-6f0a3d9c7e21",
    "expectedDefinitionRevision": 1,
    "expectedStateRevision": 1,
    "edits": [
      { "kind": "set", "fieldId": "miller_fate", "value": "rescued" },
      { "kind": "set", "fieldId": "ledger_found", "value": true },
      {
        "kind": "appendRow",
        "fieldId": "clues",
        "rowId": "7d0c0f0e-52f4-4b53-9a0e-0c1c2f1f6a11",
        "cells": { "clue": "Wax seal of the Drowned Hand", "found_in": "Mill office", "shared": false }
      }
    ],
    "reason": "Session 3: the party freed Odran and took the ledger"
  }
}
```

| Edit `kind` | Keys | Does |
| --- | --- | --- |
| `set` | `fieldId`, `value` | Replaces the field's value. `null` clears it to not recorded. For a table, `value` is the full row list |
| `appendRow` | `fieldId`, `rowId`, `cells` | Adds a row with a new `rowId` |
| `updateRow` | `fieldId`, `rowId`, `cells` | Changes the cells you name on an existing row |
| `removeRow` | `fieldId`, `rowId` | Deletes the row |

To correct an earlier mistaken write, send the fixing edits with `correctsOperationId` set to that write's `operationId`. History then links the two receipts.

## Preview and apply an action

Preview first. The preview returns `definitionRevision`, `stateRevision` and `preview`.

```json
{
  "campaignId": "<campaignId>",
  "request": {
    "moduleId": "3b1f6c1e-8a55-4c0e-9d7a-2f4f0b6a9c10",
    "actionId": "advance_alarm",
    "inputs": { "steps": 2 },
    "rowIds": []
  }
}
```

- When `preview.ok` is true, `preview.changes` lists each change with `before` and `after`.
- When `preview.ok` is false, `preview.error` has a `message` plus `reasons` or `issues`. `preview.guard` is `false` when the guard is not met and `null` when it is unknown or the inputs were invalid. It stays `true` when the guard passed but the result breaks a field's bounds.

Apply with the same `actionId`, `inputs` and `rowIds`, plus the write fields:

```json
{
  "campaignId": "<campaignId>",
  "request": {
    "moduleId": "3b1f6c1e-8a55-4c0e-9d7a-2f4f0b6a9c10",
    "actionId": "advance_alarm",
    "inputs": { "steps": 2 },
    "rowIds": [],
    "operationId": "e2f4a6c8-1b3d-4f5a-9c7e-0a2b4c6d8e10",
    "expectedDefinitionRevision": 1,
    "expectedStateRevision": 2,
    "reason": "The fighter kicked in the sluice gate"
  }
}
```

Rules:

- `rowIds` holds exactly one new UUID for each `appendRow` effect in the action, in effect order. An action with no `appendRow` takes an empty list.
- A row input takes the `rowId` string of a current row in that input's table.
- The guard is evaluated again when you apply. A passing preview does not authorize a later apply if the state changed in between.
- Keep the same `rowIds` when you retry, so the retry cannot add a second row.

## Replace the source

1. Call `get_campaign_tracker` for the current `source` and both revisions.
2. Edit the source. Call `preview_campaign_tracker` with `source` and `moduleId`.
3. Read `migration`: `addedFieldIds`, `removedFieldIds`, `changes`, and `required`. Each `required` entry names a `fieldId`, a `message` and the `choices` allowed for it.
4. If `required` is not empty, agree a choice for each field with the user and preview again with `migration.choices` until `migration.ok` is true.
5. Call `save_campaign_tracker` with the same `moduleId`, a new `operationId`, both current revisions, the new `source`, and the same `migration`. Do not send `install`; it applies only when creating.

| Choice | Payload | Effect |
| --- | --- | --- |
| Discard | `{ "kind": "discard" }` | Deletes the recorded value that no longer fits |
| Rename | `{ "kind": "renameFrom", "fieldId": "<old field id>" }`, keyed by the new field id | Carries the old field's value to the new field |
| Map enum | `{ "kind": "mapEnum", "values": { "<old value>": "<new value or null>" } }` | Rewrites recorded enum values |

`migration.seed` supplies values for newly added fields. Without it, added fields start not recorded.

Replacing the source raises `definitionRevision`. `stateRevision` rises only if values changed. Editing labels, help text or the Markdown body keeps every value.

## Export and import

`get_campaign_tracker` returns `snapshot`: the `source`, the `values`, both revisions and resolved references. To move a tracker to another campaign, save it there with a new `moduleId`, revisions `0` and `0`, the snapshot's `source`, and `install: { "mode": "existing", "seed": <snapshot values> }`. Preview with the same `install` first: `unresolvedReferences` lists references that do not exist in the destination. Remove or replace those in the seed before saving.

A snapshot contains private DM facts. Do not store it anywhere players can read.

## History and receipts

`get_campaign_tracker_history` returns `receipts`, newest first, with `nextCursor` when more exist. Pass `limit` (1 to 200) and `cursor` to page. Pass `operationId` to fetch one receipt.

Each receipt has `operationId`, `kind` (`create`, `replaceDefinition`, `updateState`, `applyAction`, `archive` or `restore`), `actionId` for actions, the definition and state revisions before and after, `changes`, `reason`, `evidence`, `correctsOperationId`, `observed` live facts, the member who made it and `createdAt`. Receipts are kept for the life of the tracker.

After a lost response: call history with the `operationId`. A receipt means the write landed; read the tracker and continue. An operation not found error means it did not; send the identical request again.

## Archive and restore

`archive_campaign_tracker` takes `moduleId`, a new `operationId`, `expectedDefinitionRevision` and `archived`. Archiving raises `definitionRevision`, hides the tracker from `list_campaign_trackers` unless `includeArchived` is true, and blocks value changes. The source, values and history are kept. Send `archived: false` to restore. There is no delete.
