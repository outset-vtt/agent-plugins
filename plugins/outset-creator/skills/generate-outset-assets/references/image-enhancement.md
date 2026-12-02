# Image enhancement

Read this to repaint a saved image in a chosen style: polish a rough map, colorize line art, or restyle an illustration or thumbnail. Enhancement produces a candidate. The saved image changes only when you apply the candidate, and the original is kept.

## Identifiers

Enhancement uses two ids for the same asset. Read both from `get_asset_library_item`:

- `id` is the library item id. `estimate_asset_image_enhancement` and `enhance_asset_image` take it as `libraryItemId`, with `currentRevisionId` as `expectedCurrentRevisionId`.
- `assetId` is the asset id. `list_asset_image_enhancements` and `restore_asset_image_revision` take this one.

An enhancement job has its own `revision` and a `sourceImageRevision`. Apply needs both.

## Choose the request

| Field | Values |
| --- | --- |
| `fileKey` | `image` (illustration or Handout picture), `mapImage` (a map), `thumbnail` |
| `purpose` | `map` with `mapImage`; `artwork` with `image` and `thumbnail`. Any other pairing is rejected |
| `preset` | `polished-fantasy`, `colorize-line-art`, `painterly`, `realistic` |
| `instructions` | Optional notes, up to 1,000 characters |

The asset must have the file named by `fileKey`.

## Enhance

1. Call `estimate_asset_image_enhancement`. Show the estimate and get approval for a ceiling.
2. Call `enhance_asset_image` with the same fields, a fresh UUID version 4 `submissionId` and the ceiling:

```json
{
  "libraryItemId": "<library item id>",
  "expectedCurrentRevisionId": "<currentRevisionId>",
  "fileKey": "mapImage",
  "purpose": "map",
  "preset": "polished-fantasy",
  "instructions": "Keep every wall, door and corridor exactly where it is. Stone floors, wooden doors.",
  "submissionId": "9e2b7c40-1d3a-4b8f-8c6e-5a4d3c2b1f09",
  "maxEstimatedCreditMicros": 300000
}
```

3. Poll `get_asset_image_enhancement` with the returned job id. `status` values: `queued`, `generating`, `awaiting_review`, `applied`, `discarded`, `failed`.
4. At `awaiting_review`, call `view_creator_image_preview` with `kind: "enhancement"`, the `jobId`, and the job `revision` as `expectedRevision`. Compare the candidate with the original. For a map, check that walls, doors and scale did not move: the grid calibration saved with the map is not redone.
5. Decide with the user:
   - `apply_asset_image_enhancement` with `jobId`, the job `revision` as `expectedJobRevision`, and the job `sourceImageRevision` as `expectedSourceImageRevision`. Free. The candidate becomes the current image.
   - `discard_asset_image_enhancement` with `jobId` and `expectedJobRevision`. Free. The original stays. Credits spent on the candidate are not returned.
6. After applying, re-read the asset with `get_asset_library_item` and use the `currentRevisionId` it returns for any later edit.

Applying changes only this personal asset. Campaign copies and published Marketplace versions keep the image they had.

## Failures

- "The source asset changed": the asset was edited after you read it. Read it again and estimate again.
- Apply conflict: the image changed after the candidate was made. The candidate is kept. Read the asset and the job again, look at both images, and apply with the current revisions only if the user still wants it.
- `failed` job: call `estimate_asset_image_enhancement_retry` with `jobId` and the job `revision` as `expectedJobRevision`, get approval, then `retry_asset_image_enhancement` with the ceiling. The retry uses the same source and settings. To change settings, start a new enhancement.
- Lost the job id: `list_asset_image_enhancements`, optionally with `assetId`.

## Restore an earlier image

Each enhanced file keeps its earlier images. In the `get_asset_library_item` result, `asset.rasterImages.byFileKey` has an entry per enhanced file key with `revision` (a number), `currentRevisionId`, `originalRevisionId` and the retained `revisions`, each with an `id`.

Call `restore_asset_image_revision` with:

```json
{
  "source": { "kind": "library-asset", "assetId": "<assetId>", "fileKey": "mapImage" },
  "fileKey": "mapImage",
  "revisionId": "<id of the retained image to restore>",
  "expectedSourceImageRevision": 2
}
```

`expectedSourceImageRevision` is the current `revision` number for that file key. Restoring is free and does not delete the other retained images. A mismatch means the image changed; read the asset again.

This restores one image file. To roll back the whole asset (name, model settings, rules), use `restore_asset_version` in [library housekeeping](library-housekeeping.md).
