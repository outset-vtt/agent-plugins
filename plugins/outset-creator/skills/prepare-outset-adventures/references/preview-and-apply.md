# Preview and apply an adventure package

## Read the preview

| Field | Meaning |
| --- | --- |
| `previewHash`, `packageId` | Pass both to apply |
| `readiness.ready` | Apply refuses while this is false |
| `readiness.diagnostics` | Each has `severity`, `code`, `message` and often a `path` into the package |
| `sceneBuilds[].build` | The child scene preview: `id`, `sceneId`, `diff`, `warnings`, `estimate` |
| `visualDiff` | One summary per item, by `key` and `domain` |
| `estimate` | `expectedCreditMicros` and `reservationCreditMicros` for the whole package |

To show the DM a picture of a scene, call `get_scene_build_preview_artifact` with that build's `id`. Never apply child scene builds yourself; the package applies them. Previewing the identical package again returns the stored preview.

## Apply, poll and resume

```json
{
  "campaignId": "<campaignId>",
  "packageId": "6f0c1e52-3b7a-4c1d-9e2f-0a1b2c3d4e5f",
  "previewHash": "9c1f4e2a7b3d5f60819a2b4c6d8e0f1a3b5c7d9e1f20426486a8cae0b2d4f617",
  "maxEstimatedCreditMicros": 0
}
```

`maxEstimatedCreditMicros` is the ceiling the DM approved, at least `estimate.reservationCreditMicros`. Use 0 when nothing is generated.

The operation has `status`, `items` (each with `key`, `domain`, `status`, `resolvedIds`, `error`) and `sceneBuilds` (each with `key`, `buildId`, `status`).

| Operation `status` | Do |
| --- | --- |
| `pending` | A scene build or placement is still running, and the items that wait on it (its notes, traps, loot and portals included) are not applied yet. Poll `get_scene_build_summary` with each `buildId`. When they finish, call `apply_adventure_package` again with the same arguments to resume; it skips completed items. Repeat until `completed` |
| `completed` | Terminal. Read `resolvedIds` for the new ids |
| `failed` | The apply call returned an error. Read `error` and the failed item with `get_adventure_package_operation`. Earlier items stay applied. Fix the cause, then call apply again with the same arguments |

A scene build that finishes with failed generation items stops the package. Retry those items with `retry_scene_build_items` (see `build-outset-scenes`), then call apply again. If an existing scene changed after the preview, its build is refused and the package fails. Build a new package, with a new `packageId` and `submissionId`, against the scene's current `revision`, holding only the items not yet completed.
