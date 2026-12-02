# Publishing products

Read this before publishing a scene, an adventure or an asset, releasing a new version, or editing, withdrawing or relisting a listing.

## Contents

- What the preview fixes
- Cover
- Preview a scene or adventure
- Preview an asset
- Rights (summary; detail in rights.md)
- Publish and poll
- Release a new version
- Edit, withdraw and relist
- Failures

## What the preview fixes

A publication preview captures the exact content that will be sold and returns:

| Field | Use |
| --- | --- |
| `id` | Pass as `previewId` to the rights and publish tools |
| `previewHash` | Pass unchanged to the rights and publish tools |
| `status` | `ready`, `blocked` or `expired` |
| `diagnostics` | Each has `code`, `severity` (`error` or `warning`) and `message` |
| `sourceRevisions` | The exact source state captured |
| `expiresAt` | 24 hours after creation |

Any edit to the source after the preview makes publishing fail. Preview again, and get the seller's approval again for the new preview. Rights submitted for the old preview do not carry over.

Publishing packages a clean starting state. For scenes and adventures, encounters, audio playback, conditions, revealed areas, exploration, traps and loot are reset to their starting state. The selected scenes' private DM content is packaged for the buyer's DM: keyed GM notes, traps, loot containers, object interactions, doors, sound cues, encounter scripts, scene briefings, and hidden creatures and objects. An adventure also carries the campaign's encounter presets, roll tables, item definitions, campaign briefing, compendium documents (those shared with selected members reach only the buyer's DM), handouts linked from notes, and the source of every campaign tracker that is not archived (buyers start with fresh values). Party inventory, journal notes and live play state stay behind. Tell the seller, so they remove or archive anything they do not want to sell.

Preview blocks on content the seller cannot redistribute or that would break for a buyer: assets bought from another seller, portals to scenes outside the selection, unresolved references, and loot that was already taken and cannot be restored. Fix these in the campaign, then preview again.

## Cover

Choose one source for the cover image:

| Source | How |
| --- | --- |
| An uploaded image | Call `stage_marketplace_product_cover` with `imageBase64` (PNG, JPEG or WebP, up to 10 MiB). Pass the returned `id` as `coverId`. A staged cover lasts 24 hours |
| A scene's top-down view | Pass `coverSceneId` (scenes and adventures only) |
| The asset's current preview image | Pass `useAssetPreview: true` (assets only) |
| The previous version's cover | Pass `productId` and no cover argument |

With no cover argument on a first release, the server uses the default for that kind. Show the seller which cover will be used before publishing.

## Preview a scene or adventure

The seller must be a DM of the campaign. A scene product takes exactly one scene id. An adventure takes 1 to 25 scene ids in play order. Archived scenes cannot be published. Resolve ids with `list_campaign_scenes`.

```json
{
  "campaignId": "<campaignId>",
  "productKind": "adventure",
  "sceneIds": ["<mill yard sceneId>", "<mill cellar sceneId>", "<upper loft sceneId>"],
  "coverSceneId": "<mill yard sceneId>",
  "overview": "A two-session rescue for new parties. The cult's alarm rises as the party makes noise.",
  "compatibility": {
    "partySize": { "min": 3, "max": 5 },
    "levelRange": { "min": 1, "max": 2 },
    "playTime": { "unit": "sessions", "min": 1, "max": 2 },
    "tags": ["rescue", "cult", "starter"],
    "contentWarnings": ["kidnapping"]
  }
}
```

- `compatibility.tags` and `compatibility.contentWarnings` are required. Send empty lists if there are none. Ask the seller for content warnings; do not guess them.
- `actorSheetIds` adds pregenerated characters. `macroIds` adds macros. Sheets used by tokens in the selected scenes are included without listing them.
- `overview` is the long description packaged with the product, up to 50,000 characters.

## Preview an asset

Read the asset with `get_asset_library_item` and pass its id and current revision id:

```json
{
  "libraryItemId": "<libraryItemId>",
  "libraryRevisionId": "<currentRevisionId>",
  "useAssetPreview": true
}
```

- The preview packages that exact revision. If the asset changes afterward, preview again.
- A character or monster model needs its front direction approved before it can be published (see generate-outset-assets).
- A warning with code source_transfer means this product was last published from a different personal asset, and publishing will move the product's link to this one. Show the seller both asset names from the message before continuing.

## Rights

Call `get_marketplace_rights_policy` before publishing. When `reviewRequired` is false, ask the seller to confirm they hold distribution rights to everything in the preview, then publish with `rightsConfirmed: true`. When it is true, a declaration must be submitted and approved first: read [rights](rights.md).

## Publish and poll

```json
{
  "submissionId": "b7c1d2e3-4f50-4a61-9b72-8c93d0e1f2a3",
  "previewId": "<id from the publication preview>",
  "previewHash": "9f2c4e6a8b0d1f3a5c7e9b1d3f5a7c9e0b2d4f6a8c0e1a3b5d7f9c1e3a5b7d9f",
  "priceCreditMicros": 4500000,
  "title": "The Sunken Mill",
  "description": "A two-session rescue adventure for levels 1 to 2, with three mapped scenes.",
  "releaseNotes": "First release.",
  "rightsConfirmed": true
}
```

- `title` is up to 120 characters, `description` up to 2,000, `releaseNotes` up to 20,000. All three are required.
- `priceCreditMicros` is a multiple of 10,000. Use 0 for a free product. The example is 4.50 credits. On each paid sale the seller receives 80 percent of the price in credits and Outset keeps 20 percent.
- The call returns a publication with `id` and `status`. Poll `get_marketplace_product_publication` until `status` is `succeeded` or `failed`. `queued` and `running` are not finished.
- On `succeeded`, read `productId` and `versionId`. On `failed`, read `failureReason`.
- Retry an uncertain response with the same `submissionId` and input. A new `submissionId` on a new product creates a second listing.

## Release a new version

1. Read the product with `get_marketplace_product`. Keep `id` and `latestVersionId`.
2. Preview with `productId` set. Without a cover argument the published cover is kept.
3. Publish with `productId` and `expectedLatestVersionId` together. `releaseNotes` must say what changed.
4. Send the product's current `priceCreditMicros`. A new version does not change the price; use `update_marketplace_product` for that.

Buyers who already own the product can install the new version. Copies they already installed do not change. A withdrawn listing cannot receive a new version; relist first.

## Edit, withdraw and relist

`update_marketplace_product` changes the listing only. It never changes a published version.

```json
{
  "productId": "<productId>",
  "expectedUpdatedAt": "2026-03-14T18:22:05.000Z",
  "title": "The Sunken Mill",
  "description": "A two-session rescue adventure for levels 1 to 2, with three mapped scenes.",
  "priceCreditMicros": 3000000,
  "status": "active"
}
```

- `expectedUpdatedAt` is the product's `updatedAt` from `get_marketplace_product`. If the listing changed since, the call fails; reload and retry.
- `title`, `description` and `priceCreditMicros` are always required. Send the current values for the ones you are not changing.
- **Withdraw**: send `status: "withdrawn"`. New sales and new versions stop. Existing buyers keep access to every version and can still install.
- **Relist**: send `status: "active"` and `rightsConfirmed: true`, after the seller confirms again that they hold the rights. Relisting runs the same rights checks as publishing.
- Find withdrawn listings with `list_owned_marketplace_products` and `sellerOnly: true`.
- A product with `status` copyright_disabled is under a copyright hold. It cannot be edited, relisted or given a new version through these tools.

## Failures

| Failure | Do this |
| --- | --- |
| Preview `status` is `blocked` | Fix each `error` diagnostic in the source content, preview again |
| The product changed after this preview | Preview again and get approval again |
| The preview or staged cover expired | Stage the cover again if used, preview again |
| The release needs an approved rights declaration | The review is not approved yet. Report it as pending |
| Asked to accept the publisher agreement | The seller accepts it in the Outset app, then retry |
| Only the creator can publish updates | The user is not the product's seller. Stop |
| Publishing a new version cannot change the listing price | Send the product's current price, then change it with `update_marketplace_product` |
| Scene and adventure products, or rules packs, are not enabled | Outset has that product kind switched off. Report it; nothing in the request fixes it |
| The listing changed, reload before editing | Read the product again and use the new `updatedAt` |
| Publication `failed` with a source changed or source linked elsewhere reason | The asset link changed after the preview, or the asset already backs another product. Preview again; do not retry the same submission |
