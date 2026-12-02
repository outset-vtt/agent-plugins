# Library housekeeping

Read this to rename or archive a personal asset, correct how a 3D model faces, stands, is sized or emits light, go back to an earlier version, update a monster's rules, or audit campaign copies. None of these tools spends credits.

## Contents

- How versions work
- Rename, archive, unarchive
- Facing, grounding and size
- Light position
- History and restore
- Monster rules updates
- Campaign copies
- Administrator tools

## How versions work

A personal asset has a stable library item `id` and a `currentRevisionId`. Every edit below saves a new version and returns a new `currentRevisionId`. Edits take the revision you last read as `expectedCurrentRevisionId`; if the asset changed since, the edit is rejected. Read the asset again with `get_asset_library_item` and redo the edit.

Edits change the personal asset only. Campaign copies and published Marketplace versions are never rewritten. To use an edited asset in a campaign, add it again with `add_asset_to_campaign`; that makes a new copy.

Edits that take a `submissionId` are safe to repeat with the same id and input after a lost response. The same id with different input is rejected.

## Rename, archive, unarchive

| Tool | Input | Effect |
| --- | --- | --- |
| `rename_asset` | `libraryItemId`, `expectedCurrentRevisionId`, UUID v4 `submissionId`, `name` (1 to 120 characters) | New version with the new name. Model, thumbnail, facing and stats are kept. |
| `archive_asset` | `libraryItemId` | Hides the asset from the default library list. Campaign copies and listings remain. |
| `unarchive_asset` | `libraryItemId` | Shows it again. |

List archived assets with `list_asset_library` and `archived: true`. Archiving is not deletion and is reversible; there is no delete tool.

## Facing, grounding and size

These tools apply to a ready character, monster or prop that has a static `.glb` model, with Y up. Rigged or morphing models are rejected. A generated creature that is still waiting for its model-front review must finish that review first (see the main skill file).

Use `set_asset_front_direction` when you already know the correct front offset in whole degrees and need no picture: `libraryItemId`, `expectedCurrentRevisionId`, `modelFrontOffsetDegrees` (0 to 359).

Use the alignment pair when you need to see the model, set where it touches the ground, or set a real-world size:

1. Read the asset and keep `currentRevisionId`.
2. Call `preview_asset_model_alignment` without `alignment`. It returns a PNG of the current model from the front, side, top and a gameplay angle, with measured size, bounds, lowest point and how far any geometry sits below ground.
3. Build a candidate `alignment`:
   - `modelFrontOffsetDegrees`: whole degrees so the model's front faces `+Z`.
   - `groundAnchor`: `null` to rest the lowest point of the model on the ground, or `{ "schemaVersion": 1, "point": [x, y, z] }` to choose the point that sits on the ground. Each value is a fraction from 0 to 1 across the model's original, unrotated bounding box. Use an explicit point when a base, cape or weapon tip hangs below the feet.
   - `physicalScale`: omit to keep the current size, `null` to return to the default fit, or a measurement. `kind` is `body` for creatures and `object` for props; the other pairing is rejected. `referenceLength` is a length measured on the model in its own units (a creature's standing body height without weapons or base, or a meaningful prop dimension). `targetFeet` is that same length in feet. The model is scaled uniformly; the creature's tactical size on the grid is not changed.
4. Call `preview_asset_model_alignment` with the candidate. It returns current and proposed rows side by side, plus `artifactId`.
5. Look at the picture. The numbers describe geometry; they do not tell you which points are feet or which side is the face. Check that the feet touch the ground line and note anything reported below ground.
6. Call `apply_asset_model_alignment` with the same `libraryItemId`, `expectedCurrentRevisionId` and `alignment`, the returned `artifactId` and a fresh UUID v4 `submissionId`:

```json
{
  "libraryItemId": "<library item id>",
  "expectedCurrentRevisionId": "<currentRevisionId>",
  "alignment": {
    "modelFrontOffsetDegrees": 90,
    "groundAnchor": { "schemaVersion": 1, "point": [0.48, 0.05, 0.48] },
    "physicalScale": { "schemaVersion": 1, "kind": "body", "referenceLength": 1.62, "targetFeet": 6 }
  },
  "artifactId": "model-alignment-50d858e0985ecc7f60418aaf0cc5ab587f42c2570a884095a9e8ccacd0f6545c",
  "submissionId": "b7e1c2d3-4f5a-4b6c-8d7e-9f0a1b2c3d4e"
}
```

7. Preview the returned revision once more without `alignment` to confirm what was saved.

Only one alignment render runs at a time. A busy error is safe to retry after a short wait. "The preview no longer matches" means the asset or candidate changed; preview again.

Alignment does not rotate tokens already on a map and does not redraw the thumbnail. Render a new thumbnail with the snapshot tools in [uploads and thumbnails](uploads-and-thumbnails.md).

## Light position

When an asset is used as a light source in a scene, the light is drawn from an anchor point on the model. The default is just above the top center. Move it for a lantern on a pole, a brazier bowl or a glowing eye.

Call `set_asset_light_anchor` with `libraryItemId`, `expectedCurrentRevisionId`, a UUID v4 `submissionId` and `anchor`:

- `[x, y, z]` as fractions of the fitted model's bounds, each from -2 to 3. `[0.5, 1.05, 0.5]` is the default position; `[0.5, 0.5, 0.5]` is the center of the model.
- `null` to remove the saved anchor and return to the default.

It works on a ready prop, terrain, monster or character with a 3D model. The result has `repeated: true` when the call was an identical retry. The anchor moves where the light is drawn; it does not change the light's range or what creatures can see. Whether an entity emits light at all is set per scene in `build-outset-scenes`.

## History and restore

`list_asset_history` returns every saved version of one asset: `id`, `revisionNumber`, `reason`, `createdAt`, and `current: true` on the live one.

To go back, call `restore_asset_version` with `libraryItemId`, the chosen version `id` as `revisionId`, the live version as `expectedCurrentRevisionId`, and a fresh UUID v4 `submissionId`. Restoring copies the old version forward as a new version. Nothing is deleted, so a restore can itself be undone.

To restore only an image file inside an asset, use `restore_asset_image_revision` in [image enhancement](image-enhancement.md).

## Monster rules updates

A personal monster with bound stats records the rules it was made for. When Outset changes how those rules work, `get_asset_library_item` shows it under `rulesSupport`.

1. Call `preview_asset_rules_update` with `libraryItemId`. It returns `impact`, the visible `changes` (`label`, `before`, `after`), `behaviorLabels`, `warnings` and an `updateToken`.
   - `impact: "presentation"`: displayed values change.
   - `impact: "behavior"`: displayed stats are the same but actions or features work differently in play.
2. Show the changes to the user.
3. On approval, call `apply_asset_rules_update` with `libraryItemId`, the `updateToken` and a fresh UUID v4 `submissionId`. It saves a new version.

The preview is rejected when the asset is not a monster with stats, when it already works with current rules, or when no update is available. A token is rejected once the asset or the rules changed; preview again.

Monsters already in a campaign are not updated. Editing a monster sheet inside a campaign belongs to `manage-outset-monsters`.

## Campaign copies

`list_asset_installations` pages the account's installations. Filter by `libraryItemId` to see which campaigns hold a copy of an asset, or by `campaignId` to see what a campaign received. Each entry has the `status`, `warnings`, the campaign and the copy's ids. `get_asset_installation` reads one.

Installation `status` values: `queued`, `authorizing`, `materializing`, `projecting`, `ready`, `failed`. Only `ready` and `failed` are terminal.

Use this before editing a widely used asset so you can tell the user which campaigns still hold the older copy.

## Administrator tools

`list_supported_rules_targets` and `set_supported_rules_target` are for Outset administrators and are rejected for other accounts. Do not call them for asset work.
