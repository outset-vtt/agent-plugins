---
name: create-outset-terrain-kits
description: Author modular terrain kits in Outset through MCP. Use to plan, generate, review, repair, install or publish a terrain kit, dungeon tiles, modular walls, floors, doors, stairs, or outdoor grass, path and road tiles. Not for placing kit pieces in a scene (build-outset-scenes) or buying and installing other people's kits (use-outset-marketplace).
---

# Create Outset terrain kits

A terrain kit is a set of modular pieces (floors, walls, corners, openings, stairs, dressing) in one style that snap together on the grid. This skill takes a kit from a style brief to approved pieces, then installs it privately in a campaign or publishes it.

## Before you start

- Tools: the terrain creator tools named in the steps below. Read the [tool map](references/tool-map.md) when a step does not name the tool you need.
- Scopes: reads need `assets:read`. Draft edits and piece review add `assets:write`. Every estimate and paid step adds `assets:generate`. Private installation needs `assets:read`, `assets:write`, `scenes:read` and `scenes:write`, and the user must be a DM of the campaign. Publication needs `marketplace:write` and `marketplace:products:publish`.
- If the Outset tools are missing, read the `use-outset` skill.

Three rules apply to every step:

- Copy ids from `get_terrain_kit_draft`: `draft.id`, `draft.revision`, `pieces[].id`, `guidedArtifacts[].id`, `generationItems[].id`. Never guess an id from a name.
- Each paid call takes a UUID v4 `submissionId` and a `maxEstimatedCreditMicros` ceiling. Repeating the same id with the same input is a safe retry, including after a lost response. Changed input needs a new id.
- Run the matching estimate first. Show the user `estimatedCreditMicros`, `reservationCreditMicros` and `availableCreditMicros`, and get approval. The server refuses the paid call when its current `reservationCreditMicros` is above your ceiling, so pass the approved reservation as the ceiling. Only `approve_terrain_references` (step 6) spends credits with no ceiling.

## Lifecycle

A new kit moves through `draft.guidedStage` values `mock-scene`, `master-board`, `masters`, `pieces`, `review`, `published`. After every write, re-read the draft: `guidedStage`, the statuses in `guidedArtifacts` and `generationItems`, and the `activitySummary` counts say what is pending.

1. **Catalog and plan.** Read [planning and profiles](references/planning-and-profiles.md) to choose the profiles and templates. Call `get_terrain_creator_catalog` for template ids, then `plan_terrain_kit` with the `constructionProfile`, the optional `templateIds` and a `generationProfile`. It returns `templateCatalogId`, the final `templateIds` with required pieces added, and each component's `method`: `shared-surface` (built free from material masters) or `generated-model` (paid). Show the plan and say that a kit is paid in several steps, each with its own estimate.
2. **Create the draft.** Call `create_terrain_kit` with the plan's `templateCatalogId` and `templateIds`. Creation is free. Both profiles are fixed for the life of the draft.
3. **Art direction scene.** Estimate and generate the `mock-scene` artifact. Poll the draft until the artifact status is `review` (or `failed`). Show it with `view_terrain_reference` (`kind: "guided"`, the artifact id as `artifactId`).
4. **Approve forward.** At each guided stage, show the image, call `estimate_terrain_guided_approval` with the artifact ids, then `approve_terrain_guided_artifacts`. Approval starts the next stage's paid work: the scene starts the `master-board`, the board starts the material masters, and the masters start the pieces. Approve all masters of the kit in one call (`floor-master` and `wall-master`, or `grass-master`, `path-master` and `road-master` for outdoor); they are locked once piece generation starts.
5. **Change an image.** Call `reject_terrain_guided_artifact` with notes, then estimate and generate a replacement of the same `kind` with `retryOfArtifactId` and `refinementNotes`. A `failed` artifact is replaced the same way without the rejection.
6. **Piece references.** Each `generated-model` component first produces a 2D reference. Items in `generationItems` with status `reference-review` wait for you. View each with `view_terrain_reference` (`kind: "generation"`, the item id as `artifactId`). Approving starts the paid 3D model for each item, and the masters estimate in step 4 covered the reference images only. Before approving, call `estimate_terrain_generation` with those items' `pieceDraftId` values. Its `components` list has one entry per kind of work: show the user the "3D asset generation" entry, which is the model cost for those pieces. The reference entry is already paid. Then call `approve_terrain_references` with the accepted item ids, one call per `batchId`. A kit with no generated-model components skips this step.
7. **Wait for models.** Poll `get_terrain_kit_draft` until `activitySummary.activeWorkItems` is 0. Each piece then has `reviewStatus` `review`, `invalid` or `missing`.
8. **Preview and approve pieces.** Call `preview_terrain_kit` with `expectedRevision` set to `draft.revision`, `selection: "inspection"`, `view: "showcase"` and up to twelve `pieceDraftIds`. Show the image, then call `approve_terrain_piece_preview` with the exact same preview input and the returned `previewId`. One call approves one piece, and each approval voids the `previewId`, so render again before the next piece. Read [review and repair](references/review-and-repair.md) for views, yaw correction and limits.
9. **Repair.** Retry failed items, regenerate rejected references or rebuild selected components. Each has its own estimate and is covered in the same reference.
10. **Assembly proof.** Approving the last required piece moves the stage to `review`. Call `preview_terrain_kit` with only `draftId` and `expectedRevision`: it assembles a room from approved pieces, or fails naming the missing ones.
11. **Deliver.** For private use, resolve the campaign id with `list_campaign_scenes`, call `preview_private_terrain_installation` with `draftId` and `campaignId`, show its `pieceCount` and `assetCount`, then call `install_private_terrain_kit` with the same ids, the returned `previewHash` and a new `submissionId`. It spends no credits and includes approved pieces only. To retry, repeat the same `submissionId`; a new one installs a second copy. Read [install and publish](references/install-and-publish.md) before publishing, archiving or regenerating a kit.

## Worked example: plan, create, first paid step

```json
{ "tool": "plan_terrain_kit",
  "arguments": {
    "constructionProfile": "masonry",
    "templateIds": ["dungeon-floor-2x2", "dungeon-wall-straight-2", "dungeon-door-single-closed"],
    "generationProfile": { "schemaVersion": 1, "technique": "shared-surfaces", "height": "residential" } } }
```

The plan adds the required pieces. Pass on its `templateCatalogId` and `templateIds`:

```json
{ "tool": "create_terrain_kit",
  "arguments": {
    "name": "Sunken Abbey",
    "description": "Flooded monastery cellars in pale limestone.",
    "stylePrompt": "Weathered pale limestone blocks, green waterline staining, iron-banded oak doors.",
    "constructionProfile": "masonry",
    "templateCatalogId": "dungeon-kit-80-v2",
    "templateIds": ["dungeon-floor-1x1", "dungeon-floor-2x2", "dungeon-wall-straight-1", "dungeon-wall-straight-2", "dungeon-wall-corner-90", "dungeon-arch-open", "dungeon-door-single-closed"],
    "generationProfile": { "schemaVersion": 1, "technique": "shared-surfaces", "height": "residential" } } }
```

Call `estimate_terrain_guided_artifact` with `{ "draftId": "<draft.id>", "kind": "mock-scene" }`, show the estimate, and after approval:

```json
{ "tool": "generate_terrain_guided_artifact",
  "arguments": {
    "draftId": "<draft.id>",
    "kind": "mock-scene",
    "submissionId": "6f1c2f0e-8f43-4c6e-9d0b-2a51b7c3e9a4",
    "maxEstimatedCreditMicros": 400000 } }
```

400000 stands in for the approved reservation. Never approve an image the user has not seen: the approvals in steps 4 and 6 spend credits.

## Recover from the usual failures

| Symptom | Do this |
| --- | --- |
| Paid call refused because the estimate increased | Estimate again, show the new amount, send the new ceiling. |
| `draft.waitingForCredits` is set after `approve_terrain_guided_artifacts` | The approval is saved but no work started. After the user adds credits, call `resume_terrain_guided_generation` with a new `submissionId` and a ceiling covering `requiredCreditMicros`. Every other paid call is refused outright when credits are short. |
| A preview fails for memory or size | Render fewer pieces. Regenerating assets does not fix it and costs credits. |
| Approval says the preview no longer matches | Render a fresh preview and approve that one. |
| Published or archived kit refuses edits | A published kit is immutable: create a separate draft with `regenerate_terrain_kit`. Restore an archived kit with `unarchive_terrain_kit`. |

## Finish

**Verify.** Re-read `get_terrain_kit_draft` and confirm: `activitySummary.activeWorkItems`, `pendingReferenceReviews`, `pendingModelReviews` and `pendingGuidedReviews` are 0, and every required piece has `reviewStatus` `approved`. Confirm the returned `installationId` or `listingId`.

**Report.** The draft id and name, approved and held piece counts, credits approved per paid step, the installation or listing id, and each unapproved piece with the reason. The `build-outset-scenes` skill places installed pieces in a scene.
