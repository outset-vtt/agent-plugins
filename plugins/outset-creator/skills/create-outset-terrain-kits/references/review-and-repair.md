# Review and repair

Read this when references or models are ready to review, when a preview or approval fails, or when a piece needs a retry or a rebuild.

## Contents

- States to read in the draft
- Reviewing 2D references
- Rendering previews
- What to look for
- Approving a piece
- Rejecting a piece
- Retrying a failed item
- Rebuilding components
- Generating pieces yourself

## States to read in the draft

`get_terrain_kit_draft` is the source of truth. Poll it while `activitySummary.activeWorkItems` is above 0.

| Object | Field | Values |
| --- | --- | --- |
| `draft` | `status` | `draft`, `generating`, `review`, `ready`, `published`, `archived` |
| `draft` | `guidedStage` | `mock-scene`, `master-board`, `masters`, `pieces`, `review`, `published` |
| `guidedArtifacts[]` | `status` | `queued`, `generating`, `review`, `approved`, `rejected`, `failed` |
| `pieces[]` | `reviewStatus` | `missing`, `generating`, `invalid`, `review`, `approved`, `rejected` |
| `batches[]` | `status` | `queued`, `running`, `reference-review`, `ready`, `partial`, `failed` |
| `generationItems[]` | `status` | `queued`, `generating`, `reference-review`, `reference-rejected`, `validating`, `review`, `ready`, `failed` |

One generation item is one component of one piece. A piece with a frame and a leaf has two items.

Three facts prevent wrong conclusions:

- Only `pieces[].reviewStatus` `approved` means a piece is approved. An item status of `review` or `ready` describes a model result, not an approval.
- Draft status `ready` means every required piece is approved. It does not mean every optional piece is approved.
- Batch labels such as `reference-review` and `partial` are history and are not rewritten. Use `activitySummary` for what is pending now: `pendingGuidedReviews`, `pendingReferenceReviews`, `pendingModelReviews`, `heldPieces`, `heldComponents`.

A piece's `acceptedAssetIds` lists its approved component assets. Rejection clears it.

## Reviewing 2D references

Components with `method` `generated-model` produce a reference image first. For each item with status `reference-review`:

1. Call `view_terrain_reference` with `kind: "generation"` and the item id as `artifactId`. Show the image.
2. Accept: collect the item ids and call `approve_terrain_references`. All ids in one call must share one `batchId`; make one call per batch. The call is refused unless every id is still in `reference-review`.
3. Refuse: call `reject_terrain_reference`. The item becomes `reference-rejected` and no model work starts. Then call `estimate_terrain_reference_regeneration`, and after approval `regenerate_terrain_reference` with a `changeRequest` that says what to change. The replacement is a new item in a new batch and returns to `reference-review`.

Check each reference for geometry before style: correct footprint, straight constant-thickness walls, thin wall-free floors, freestanding dressing with no surrounding scenery. A reference with the wrong shape produces a model that fails validation or does not join its neighbors.

Approving a reference starts its paid 3D model, and the call takes no ceiling. In the guided flow and after `regenerate_terrain_reference`, the estimate the user approved earlier covered the reference image only. Before approving, call `estimate_terrain_generation` with the items' `pieceDraftId` values. In its `components` list, the entry labelled "3D asset generation" is the model cost for every generated-model component of those pieces; divide it by their number for the cost of one model. Show that figure. The reference entry in the same list prices images that are already paid. When the batch came from `generate_terrain_pieces` or `regenerate_terrain_models` with `reviewReferences: true`, that call's estimate already included the models.

## Rendering previews

`preview_terrain_kit` is free, read-only and never changes approval. It needs `draftId` and `expectedRevision` (the current `draft.revision`). It returns an inline PNG with an angled view on the left and a top view on the right, plus `previewId`, the rendered `pieces` with their component `assetId` values, `missingCapabilities`, `omittedPieceDraftIds` and `warnings`.

| Input | Use |
| --- | --- |
| `selection` | `approved` (default) renders only approved pieces. `inspection` renders current or rejected models and is required for anything not yet approved. |
| `view` | `room` (default) compiles a 4×4 room and fails when approved coverage is missing. `showcase` lays out every eligible piece. `seam`, `corner`, `opening`, `elevation` and `dressing` frame one zone of that layout. |
| `pieceDraftIds` | One to twelve piece ids to isolate. Use with `showcase` or the matching focused view. `room` refuses it. Every component of a selected piece stays included. |
| `interactionState` | `closed` (default) or `open`, for doors, gates, portcullises and panels. |
| `showMechanics` | Overlays barriers in pink, walkable surfaces in cyan, socket directions in yellow and traversal links in green. |
| `candidates` | Try other assets or yaw without saving. See below. |

A selection that names an unknown, duplicate, incomplete or out-of-view piece fails instead of dropping it.

If a large view is refused for size or memory, render fewer pieces. If a single piece still fails, stop and report it; regenerating the asset does not fix a renderer limit and costs credits. "Rendering is busy" means two previews are already running: wait and repeat the call.

### Trying a yaw correction

A model can come back rotated. Pass `selection: "inspection"` and `candidates: [{ "pieceDraftId": "...", "assetIds": ["..."], "modelYawOffsets": [1.5708] }]`. `assetIds` and `modelYawOffsets` are in the piece's catalog component order, one asset and one yaw in radians per component. The candidate must be visible in the chosen view. Yaw is a presentation correction only; it never changes the footprint, so a model with the wrong shape needs a rebuild, not a yaw.

## What to look for

- **Seams.** Floors tile without visible steps; walls meet corners with no gap. Use `seam` and `corner`.
- **Openings.** Render `opening` in both `closed` and `open`. The leaf must swing clear and the passage must be open.
- **Surfaces.** Material direction and scale match across pieces. Mirrored wrapping can show repeated motifs on large runs.
- **Mechanics.** With `showMechanics`, barriers sit on the visible walls and walkable surfaces match the visible floor.
- **Stairs and platforms.** Use `elevation`.

Bounds fitting does not prove a level walking surface, a clear doorway or faithful materials. Look at the image.

## Approving a piece

Call `approve_terrain_piece_preview` with:

- `preview`: the exact input object you sent to `preview_terrain_kit`, including `candidates` when used.
- `previewId`: from that preview's result.
- `pieceDraftId`: the one piece to approve.
- `notes`: optional.

The server renders again and compares source files, revision, components, yaw and pixels before saving the approval and the yaw together. Any difference fails with a request for a fresh preview. No credits are spent.

Approval changes the piece's `updatedAt`, which the `previewId` is bound to. Render a new preview before approving another piece from the same view. `draft.revision` does not change on approval, so keep the same `expectedRevision`. After a lost response, re-read the piece; a saved approval cannot be repeated with the old preview.

Approving the last required piece sets `draft.guidedStage` to `review` and `draft.status` to `ready`.

`review_terrain_piece` with `approved: true` is the direct path: pass exactly one valid asset id per component in component order, and `modelYawOffsets` when calibrated. It skips the pixel check, so use it only when the user reviewed the models another way.

## Rejecting a piece

Call `review_terrain_piece` with `approved: false`, `assetIds: []` and `notes` that say why. The piece becomes held and leaves approved previews. A held required piece moves the stage back to `pieces` and blocks installation and publication; a held optional piece is left out of the delivered kit.

## Retrying a failed item

For a generation item with status `failed`: call `estimate_terrain_generation_retry`, show it, then `retry_terrain_generation_item` with the `itemId`, a new `submissionId` and the ceiling. The retry reuses the saved prompt and approved reference and does not touch sibling components. Only failed items can be retried.

When a model fails validation as an invalid file, you can instead revise its 2D reference with `regenerate_terrain_reference`.

## Rebuilding components

`regenerate_terrain_models` replaces selected components of one piece, approved or rejected, and keeps the other components.

1. Call `estimate_terrain_model_regeneration` with `pieceDraftId` and `componentIds`.
2. Show the estimate, then call `regenerate_terrain_models` with the same arguments, a new `submissionId` and the ceiling.
3. Wait for the work to finish, preview with `selection: "inspection"`, and approve.

Rules:

- Components built from a material master (`method` `shared-surface`) rebuild from that master for zero credits. Omit `refinementPrompt`; the server refuses design changes on them. Send `maxEstimatedCreditMicros: 0`. To change the materials or the height, use `regenerate_terrain_kit`.
- Generated-model components accept a `refinementPrompt`. Set `reviewReferences: true` to review the new 2D reference before the model is built.
- A component with active work or an unresolved reference review cannot be rebuilt again until that finishes.
- A piece cannot be approved while one of its components has an unfinished rebuild.

## Generating pieces yourself

The guided flow generates the initial pieces. Call `estimate_terrain_generation` and `generate_terrain_pieces` directly for pieces added with `add_terrain_kit_pieces`, or to rebuild every component of a piece that is not yet approved. Pass `reviewReferences: true` to stop at `reference-review` for each generated-model component; without it, model work runs straight through. One call covers at most 25 components. Generation is refused before the masters are approved and on published or archived kits.
