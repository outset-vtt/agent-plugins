# Installing products, rules releases and terrain kits

Read this when installing a specific kind of product, installing a rules release into a campaign, buying or installing a terrain kit, or recovering an install.

## Contents

- Search filters
- Install a product by kind
- Installation status
- Rules releases
- Terrain kits
- Failures

## Search filters

`search_marketplace_products` and `list_owned_marketplace_products` share these inputs:

| Input | Values |
| --- | --- |
| `query` | Free text, up to 200 characters |
| `kinds` | `asset`, `terrain-kit`, `rules-pack`, `scene`, `adventure` |
| `assetTypes`, `excludeAssetTypes` | `scene`, `illustration`, `handout`, `character`, `monster`, `item`, `prop`, `terrain`, `sfx` |
| `limit` | 1 to 100, default 25 |
| `cursor` | The previous page's `nextCursor`, with every other input unchanged |
| `sellerOnly` | Owned list only. Returns the user's own listings, including withdrawn ones |

Search returns active products only. The owned list returns products the user bought or sells. Each item carries `id`, `listingId`, `kind`, `title`, `sellerDisplayName`, `priceCreditMicros`, `status`, `latestVersionId`, `latestVersionNumber`, `contentCounts`, `compatibility`, `ownedByCurrentUser` and `sellerIsCurrentUser`.

`list_marketplace_product_versions` works only for a product the user owns, sells or gets through the default pack. Each version has `id`, `versionNumber`, `releaseNotes` and `publishedAt`.

## Install a product by kind

Every install is preview, approval, install, poll. The preview arguments differ by kind.

**Adventure.** Creates a new campaign with the user as DM. Send `campaignName`.

```json
{
  "productId": "<productId>",
  "versionId": "<latestVersionId>",
  "campaignName": "The Sunken Mill (Thursday group)"
}
```

The campaign stays hidden until the install succeeds, then appears in `list_campaign_scenes`. The adventure brings its own rules, scenes, private DM content, campaign trackers and assets.

**Scene.** Adds one scene to an existing campaign. Send `destinationCampaignId` (from `list_campaign_scenes`); the user must be a DM there and the grant needs `scenes:write`. The preview checks that the campaign's rules match what the scene needs and returns `generatedSceneLabels`, the label the new scene will get. An existing scene with the same label is not replaced.

**Rules pack.** Adds rules content to an existing campaign. Send `destinationCampaignId`. The preview checks it against the campaign's rules.

**Asset.** Send only `productId` and `versionId`. The install saves the release as a version of one personal asset linked to the product. Installing a later release adds a version to that same personal asset. Campaign copies made earlier do not change. To use the asset in a campaign, call `add_asset_to_campaign` afterward (see generate-outset-assets).

For every kind, read these preview fields and show them before installing:

| Field | Meaning |
| --- | --- |
| `diagnostics` | `severity` `error` blocks the install. `warning` must be shown to the user |
| `contentCounts` | What the install will create |
| `compatibility` | Rules requirement, party size, level range, play time, tags, content warnings |
| `prerequisiteInstalls` | Other product versions that will be installed first |
| `terrainKits` | For adventures, the kits their placed terrain came from |
| `id`, `previewHash`, `expiresAt` | Pass the first two to `install_marketplace_product` before the expiry (24 hours) |

Then install:

```json
{
  "productId": "<productId>",
  "submissionId": "0c9d8e7f-6a5b-4c3d-a2e1-f0a9b8c7d6e5",
  "previewId": "<id from the installation preview>",
  "previewHash": "3a5c7e9b1d3f5a7c9e0b2d4f6a8c0e1a3b5d7f9c1e3a5b7d9f9f2c4e6a8b0d1f"
}
```

## Installation status

`get_marketplace_product_installation` returns:

| Field | Values |
| --- | --- |
| `status` | `queued`, `running`, `succeeded`, `failed`, `canceled`. The last three are terminal |
| `phase` | `validating`, `reserving`, `copying-files`, `installing-campaign-content`, `writing-scenes`, `registering`, `complete` |
| `progress` | Progress of the install |
| `destinationCampaignId` | The campaign, including the one an adventure created |
| `installedSceneIds` | Scenes created |
| `failureReason` | Set on `failed` |

A large adventure takes minutes. Poll at a steady interval and do not resubmit while `status` is `queued` or `running`.

After `failed`, fix the cause and call `install_marketplace_product` again with the same `submissionId`, `previewId` and `previewHash` to resume. If the preview has expired, create a new preview and use a new `submissionId`. A failed install does not remove or refund the purchase.

## Rules releases

A rules release is a published version of a rules system or an extension to one. Installing a release changes which rules a campaign uses. It is separate from buying a rules pack product.

1. Call `list_rules_releases`. Each release has `id`, `projectName`, `projectKind` (`system-bundle` or `extension-bundle`), `version`, `releaseNotes` and `status`. Pass `projectId` to list one project's releases.
2. Call `preview_rules_release_installation` with `campaignId` and the release `id` as `releaseId`. Read `canInstall`, `currentRevision`, `targetRevision`, `affectedActorSheetCount`, `diff`, `diagnostics` and `warnings`.
3. If `canInstall` is false, report the diagnostics and stop. Show the user the diff summary, the number of affected sheets and every warning.
4. After approval, call `install_rules_release`:

```json
{
  "campaignId": "<campaignId>",
  "releaseId": "<releaseId>",
  "submissionId": "6d5e4f3a-2b1c-4d0e-9f8a-7b6c5d4e3f2a",
  "expectedCurrentRevision": "<currentRevision from the preview>",
  "confirmWarnings": true
}
```

5. Poll `get_rules_installation` with `campaignId` and the returned `id` as `installationId` until `status` is `installed` or `failed`. `pending` is not finished.

Rules:

- Send `expectedCurrentRevision` so the install fails if the campaign's rules changed after the preview. Omit it only when the preview returned no `currentRevision`.
- Send `confirmWarnings: true` only after the user has seen the warnings. When the preview has warnings and this is false, the install is refused.
- Every campaign uses D&D SRD 5.2.1 as its base system. A different system release is refused as a base; other rules content installs as an extension on top of it.
- The tool is flagged destructive because it changes the rules every sheet in the campaign uses. It is not a paid operation.
- Retry an uncertain response with the same `submissionId`.

## Terrain kits

Terrain kits have their own listing, purchase and install tools. They do not use product versions or install previews.

1. Call `list_marketplace_terrain_kits` with a `query`. Each item has `id` (the `listingId`), `title`, `sellerDisplayName`, `priceCreditMicros` and `ownedByCurrentUser`. Page with `nextCursor` and the same `query`.
2. If the kit is not owned, show the title, seller and exact price, wait for approval, then call `purchase_terrain_kit`:

```json
{
  "listingId": "<listingId>",
  "submissionId": "2a3b4c5d-6e7f-4a8b-9c0d-1e2f3a4b5c6d",
  "expectedPriceCreditMicros": 2000000
}
```

The purchase fails without charging if the price no longer matches. A price of 0 spends no credits.

3. After the user approves the destination, call `install_terrain_kit` with `listingId`, `campaignId` and a new UUID v4 `submissionId`. The user must be a DM of the campaign. The result has `installationId`, `campaignId` and `listingId`.
4. Each install with a new `submissionId` adds a separate kit installation to the campaign. Repeat the same `submissionId` to retry.

`list_owned_terrain_kit_purchases` returns every kit the user bought, including kits the seller has since withdrawn, with the `listingId` to install from. A seller can install their own published kit without buying it. With `sellerOnly: true`, `list_marketplace_terrain_kits` returns all of the user's own listings in one page.

Placing kit pieces in a scene belongs to build-outset-scenes. Authoring and publishing a kit belongs to create-outset-terrain-kits.

## Failures

| Failure | Do this |
| --- | --- |
| An active product entitlement is required | The user does not own the product, or the purchase was refunded. Acquire it first, also when it is free |
| Choose a destination campaign | A scene or rules pack preview needs `destinationCampaignId` |
| Name the new campaign | An adventure preview needs `campaignName` |
| Campaign DM access required | The user is not a DM of the destination. Pick another campaign |
| OAuth scope `scenes:write` is required for scene installation | Reconnect with that scope (see use-outset) |
| The release needs rights review before it can be acquired or installed | Outset has not cleared this release. Nothing to do but report it |
| Installation preview is unavailable, review the installation again | The preview expired or was replaced. Preview again |
| A required rules binding changed during installation | The campaign's rules changed mid-install. Preview and install again |
| Confirm the installation warnings before continuing | Show the rules warnings, then send `confirmWarnings: true` |
| A product shows `entitlementStatus` `refunded` or a copyright hold | New installs and file access are blocked. Report it; no tool here reverses it |
