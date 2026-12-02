---
name: create-outset-terrain-kits
description: Author modular terrain kits in Outset through MCP. Use to plan, generate, review, repair, install or publish a terrain kit, dungeon tiles, modular walls, floors, doors, stairs, or outdoor grass, path and road tiles. Not for placing kit pieces in a scene (build-outset-scenes) or buying and installing other people's kits (use-outset-marketplace).
---

# Create Outset terrain kits

A terrain kit is a set of modular pieces (floors, walls, corners, openings, stairs, dressing) that share one style and snap together on the grid. This skill takes a kit from a style brief to approved pieces, then installs it privately or publishes it.

## Before you start

- Tools: `get_terrain_creator_catalog`, `plan_terrain_kit`, `create_terrain_kit`, `get_terrain_kit_draft`, `list_terrain_kit_drafts`, the guided artifact tools, `view_terrain_reference`, `preview_terrain_kit`, `approve_terrain_piece_preview`, and the install or publish tools. [Tool map](references/tool-map.md) lists every tool by job.
- Scopes: reads need `assets:read`. Draft edits and piece review add `assets:write`. Every estimate and paid step adds `assets:generate`. Private installation needs `assets:write` and `scenes:write` plus current DM membership in the campaign. Publication needs `marketplace:write` and `marketplace:products:publish`.
- If the Outset tools are missing, read the `use-outset` skill.

Three rules apply to every step:

- Copy draft, piece, artifact, item and asset ids from `get_terrain_kit_draft`. Never guess an id from a name.
- Each paid call takes a lowercase UUIDv4 `submissionId` and a `maxEstimatedCreditMicros` ceiling. Repeating the same id with the same input is a safe retry. Changed input needs a new id.
- Run the matching estimate first. Show the user `estimatedCreditMicros`, `reservationCreditMicros` and `availableCreditMicros`, and get approval. The server refuses the paid call when its current `reservationCreditMicros` is above your ceiling, so pass the approved reservation as the ceiling.

## Lifecycle

A new kit moves through `draft.guidedStage` values `mock-scene`, `master-board`, `masters`, `pieces`, `review`, `published`. After every write, re-read the draft and follow `nextActions` and `activitySummary`.

1. **Catalog and plan.** Call `get_terrain_creator_catalog` for template ids and heights. Call `plan_terrain_kit` with the `constructionProfile`, the optional `templateIds` and a `generationProfile`. It returns `templateCatalogId`, the final `templateIds` with required pieces added, component counts, and each component's `method`: `shared-surface` (built free from material masters) or `generated-model` (paid). Show the plan. See [planning and profiles](references/planning-and-profiles.md).
2. **Create the draft.** Call `create_terrain_kit` with the plan's `templateCatalogId` and `templateIds`. Creation is free. The construction profile and generation profile cannot be changed later.
3. **Art direction scene.** Estimate and generate the `mock-scene` artifact. Poll the draft until the artifact status is `review` (or `failed`). Show it with `view_terrain_reference` (`kind: "guided"`).
4. **Approve forward.** For each guided stage, call `estimate_terrain_guided_approval` with the artifact ids, then `approve_terrain_guided_artifacts`. Approval starts the next stage's paid work: the scene starts the `master-board`, the board starts the material masters, and the masters start the pieces. Approve all masters of the kit in one call (`floor-master` and `wall-master`, or `grass-master`, `path-master` and `road-master` for outdoor). Masters are locked once piece generation starts.
5. **Change an image.** Call `reject_terrain_guided_artifact` with notes, then estimate and generate a replacement with `retryOfArtifactId` and `refinementNotes`.
6. **Piece references.** Pieces that need model generation first produce a 2D reference each. Items in `generationItems` with status `reference-review` wait for you. View each with `view_terrain_reference` (`kind: "generation"`, the item id as `artifactId`), then call `approve_terrain_references` with the approved item ids. This starts their 3D model work under the estimate approved in step 4; it takes no new ceiling, so approve only references the user accepted.
7. **Wait for models.** Poll `get_terrain_kit_draft` until `activitySummary.activeWorkItems` is 0. Pieces then have `reviewStatus` `review`, `invalid` or `missing`.
8. **Preview and approve pieces.** Call `preview_terrain_kit` with `selection: "inspection"`, look at the image, and call `approve_terrain_piece_preview` with the exact same preview input and the returned `previewId`. One call approves one piece. See [review and repair](references/review-and-repair.md) for views, yaw calibration and limits.
9. **Repair.** Retry failed items, regenerate rejected references or rebuild selected components. Each has its own estimate. See [review and repair](references/review-and-repair.md).
10. **Assembly proof.** When every required piece is `approved` and the stage is `review`, call `preview_terrain_kit` with the default `room` view. It fails when approved coverage is missing, which tells you what is left.
11. **Deliver.** Install the kit privately into a campaign, or publish it. See [install and publish](references/install-and-publish.md).

## Worked example: plan, create, first paid step

```json
{ "tool": "plan_terrain_kit",
  "arguments": {
    "constructionProfile": "masonry",
    "templateIds": ["dungeon-floor-2x2", "dungeon-wall-straight-2", "dungeon-door-single-closed"],
    "generationProfile": { "schemaVersion": 1, "technique": "shared-surfaces", "height": "residential" } } }
```

The plan adds the required pieces. Pass its `templateCatalogId` and `templateIds` on:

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

Then call `estimate_terrain_guided_artifact` with `{ "draftId": "<draft.id>", "kind": "mock-scene" }`, show the estimate, and after approval:

```json
{ "tool": "generate_terrain_guided_artifact",
  "arguments": {
    "draftId": "<draft.id>",
    "kind": "mock-scene",
    "submissionId": "6f1c2f0e-8f43-4c6e-9d0b-2a51b7c3e9a4",
    "maxEstimatedCreditMicros": 400000 } }
```

400000 stands in for the approved reservation.

## What to show the user

- Before each paid step: the estimate, the ceiling you will send, and what the step produces.
- Before each approval: the actual image from `view_terrain_reference` or `preview_terrain_kit`. Approving an image you did not show commits the user's credits to the next stage.
- Before publication: the price, the pieces included, and the rights declaration.

## Recover from the usual failures

| Symptom | Do this |
| --- | --- |
| Paid call refused because the estimate increased | Estimate again, show the new amount, and send a new ceiling. |
| `draft.waitingForCredits` is set after an approval | The approval is saved but no work started. After the user adds credits, call `resume_terrain_guided_generation` with a new `submissionId` and a ceiling covering `requiredCreditMicros`. |
| Stale `expectedRevision` | Re-read the draft and repeat the preview with the new `draft.revision`. |
| Response lost after a paid call | Repeat the identical request with the same `submissionId`, then read the draft. |
| A preview fails for memory or size | Render fewer pieces: `view: "showcase"` with one to twelve `pieceDraftIds`. Do not regenerate assets to work around a preview failure. |
| Piece changed before approval | Render a fresh preview and approve that one. |
| Published or archived kit refuses edits | Published files are immutable. Start a separate draft with `regenerate_terrain_kit`, or `unarchive_terrain_kit` first. |

## Finish

Re-read `get_terrain_kit_draft` and confirm: `activitySummary.activeWorkItems`, `pendingReferenceReviews`, `pendingModelReviews` and `pendingGuidedReviews` are 0, and every required piece has `reviewStatus` `approved`. For a private installation, confirm the returned `installationId`. For a publication, confirm the returned `listingId`.

Report the draft id and name, the stage, approved and held piece counts, credits approved per paid step, the installation or listing id, and each unapproved piece with the reason. To place the installed pieces, hand off to `build-outset-scenes`.
