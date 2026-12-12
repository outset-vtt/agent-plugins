# Approval and recovery

Read this before asking the user to approve a build, while following a build, and whenever a build is stale, partial, failed or needs a revert.

## Build lifecycle

| Status | Meaning | Next |
| --- | --- | --- |
| `preview` | Stored, nothing applied, nothing charged. | Verify the artifact and check what the GM requested. |
| `queued`, `generating`, `applying` | Approved and running. | Poll. |
| `completed` | Everything applied. | Verify. |
| `completed_with_errors` | Some generated inputs failed. Work that did not depend on them applied. | Retry the failed keys or accept. |
| `conflict` | The scene changed under the build. | Refresh. |
| `failed` | Nothing more will happen. | Read `error`, then refresh or start over. |
| `reverted` | The build was undone. | Done. |

The last five are terminal.

## What to keep from a preview

From `preview_scene_build`: the build `id`, `previewHash`, `baseRevision`, `diff`, `warnings`, and `estimate` (`expectedCreditMicros`, `reservationCreditMicros`, `availableCreditMicros`, `sufficientCredits`). `reservationCreditMicros` is the conservative ceiling the server will hold.

A `submissionId` is a fresh UUID v4 per blueprint. Repeating the same id with the identical blueprint is a safe retry and returns the same build. A changed blueprint needs a new id and gives a new build.

If `sufficientCredits` is false, cut generated inputs or use ready Collection items, then preview again. Do not apply.

## Inspect before approval

`inspect_scene` renders a pending build without applying it, generating anything or charging credits. Load `contract: "sceneInspection"` first.

```json
{ "request": { "target": { "kind": "build", "buildId": "<buildId>", "expectedPreviewHash": "<previewHash>" },
  "views": ["overview", "top"], "overlays": ["labels"] } }
```

- Generated inputs do not exist yet, so they appear in `pendingAssetKeys` and the result has `complete: false`. Judge layout from this render and the generated models after apply.
- `overlays: ["labels"]` numbers entities in the image; the result maps each number to an entity id.
- `output: "bounds"` returns measurements without rendering images. Use it first when you only need sizes.
- A stale revision or preview hash fails before rendering. Re-read and try again.

## Approval packet

Call `get_scene_build_preview_artifact`. It returns a PNG and metadata: `artifactId`, `stale`, `approvable`, the diff counts, `entityRemovals`, `generatedInputs` with each prompt and its cost, `warnings`, and `proposedMaxEstimatedCreditMicros`.

For a requested free, non-destructive build, check the artifact and proceed. For preview-only requests, show the result and stop. Before paid or destructive work, obtain approval for the exact changes and ceiling using the PNG and this summary.

```text
Scene: <label> in <campaign>
Creates: <counts by kind, and the important names>
Updates: <what changes>
Removes: <every removed entity and blocker by name, or none>
Generates: <each asset key and its prompt>
Warnings: <all, or none>
Credits: expected <x>, ceiling <y>, available <z>
If a generated input fails: what depends on it is skipped; the rest applies
A revert does not refund credits or delete generated assets
```

The artifact fixes the preview hash, the scene revision and the credit ceiling. If the user changes anything, or the scene changes, preview or refresh and check a new artifact. An approval of one artifact does not carry over to the next.

## Apply and follow

`approve_and_apply_scene_build_preview` takes exactly `buildId` and `artifactId`. A stale or mismatched artifact is refused with a conflict; request a new artifact and check it against the request. Calling it again for a build that is already running or done returns the current summary and does not apply twice.

Poll `get_scene_build_summary`. It reports `status`, each generated item (`pending`, `generating`, `ready`, `failed`), operation counts, `failedOperations`, and `postApplyRevision` once applied. Generation can take minutes; poll at a relaxed interval. Use `get_scene_build` when you need the full blueprint, diff and operation ledger.

## Recovery

| Situation | Do this |
| --- | --- |
| Artifact is `stale`, or status is `conflict` | `refresh_scene_build_preview` with the `buildId`. It rebases onto the current scene and keeps generated results that are already ready. Check for intervening edits and repeat the authorization check with the new artifact. |
| `completed_with_errors` | Read `get_scene_build` for the failed asset keys and `postApplyRevision`. Tell the user what is playable and what is missing. With approval of a new ceiling, call `retry_scene_build_items`. |
| `failed` | Report `error.message`. If `error.retryable` is true, refresh and check the new artifact. Otherwise fix the blueprint and preview with a new `submissionId`. |
| Scope error | Ask the user to reconnect with the missing scope. |
| Not a DM | Stop. Only a DM of the campaign can build. |
| Cursor rejected by `list_scene_build_inputs` | Restart the listing without a cursor. |
| A response was lost | Call `get_scene_build_summary` before doing anything else. Do not submit the same work under a new `submissionId`; that makes a second build. |

Retry call:

```json
{ "buildId": "<buildId>", "assetKeys": ["asset.altar"],
  "expectedSceneRevision": "<revision>", "maxEstimatedCreditMicros": 400000 }
```

`expectedSceneRevision` is the build's current `postApplyRevision`. `maxEstimatedCreditMicros` is the ceiling the user approved for these retries only. Ready results are reused and not charged again. A retry is paid and is not idempotent: do not repeat it blindly after a timeout; read the build first.

## Revert

Revert only when the user asks for it. `revert_scene_build` works on a `completed` or `completed_with_errors` build, and only while the scene's revision still equals the build's `postApplyRevision`. Any later edit to the scene, including a settings change, closes that window.

- An existing scene gets its earlier values back, with the same entity ids.
- A scene the build created is archived.
- Generated assets, Collection items and credit charges stay.

When the window has closed, undo the change with a new blueprint that removes or restores the specific entities.
