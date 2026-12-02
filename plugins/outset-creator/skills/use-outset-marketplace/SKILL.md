---
name: use-outset-marketplace
description: Find, buy, install and publish Outset Marketplace products, and install rules releases and terrain kits. Use for "search the marketplace", "buy this adventure", "publish my map", "sell my asset", "withdraw a listing", "install rules". Not for creating the content you publish (generate-outset-assets, prepare-outset-adventures) or publishing your own terrain kit (create-outset-terrain-kits).
---

# Use the Outset Marketplace

The Marketplace sells assets, scenes, adventures, rules packs and terrain kits for Outset credits. This skill covers searching, buying, installing, publishing and managing listings, plus installing rules releases and purchased terrain kits.

## Before you start

- Tools and scopes: by kind of work, in the table.
- Installing into a campaign needs the user to be a DM there (`role` is `dm` in `list_campaign_scenes`).
- If the Outset tools are missing, read the `use-outset` skill.

| Work | Tools | Scopes |
| --- | --- | --- |
| Search and read | `search_marketplace_products`, `get_marketplace_product`, `list_marketplace_product_versions`, `list_owned_marketplace_products` | `marketplace:read` |
| Buy | `purchase_marketplace_product` | `marketplace:purchase` |
| Install | `preview_marketplace_product_installation`, `install_marketplace_product`, `get_marketplace_product_installation`, `list_marketplace_product_installations` | `marketplace:install`, plus `scenes:write` for a scene |
| Resolve campaign and scene ids | `list_campaign_scenes` | `scenes:read` |
| Publish | `stage_marketplace_product_cover`, `preview_marketplace_product`, `preview_marketplace_asset_product`, `get_marketplace_rights_policy`, `submit_marketplace_rights`, `publish_marketplace_product` | `marketplace:products:publish`, `marketplace:write`, `scenes:read`, `gm-notes:read`, `traps:read`, `loot:read` (all six, for every tool in the row) |
| Track publications | `get_marketplace_product_publication`, `list_marketplace_product_publications` | `marketplace:products:publish` |
| Edit a listing | `update_marketplace_product` | `marketplace:read`, `marketplace:write` |
| Rules releases | `list_rules_releases`, `preview_rules_release_installation`, `install_rules_release`, `get_rules_installation` | `rules:read`, `rules:install` |
| Terrain kits | `list_marketplace_terrain_kits`, `list_owned_terrain_kit_purchases`, `purchase_terrain_kit`, `install_terrain_kit` | `marketplace:read`, `marketplace:purchase`, `marketplace:install` with `scenes:write` |

## How products work

- A **product** is the listing: title, description, price and status. The seller can change these at any time.
- A **version** is one immutable release of the product's content. Publishing an update adds a version; it never changes an earlier one.
- Buying grants an entitlement to every version of the product, for unlimited installs. A free product (price 0) still has to be acquired with `purchase_marketplace_product` before it can be installed; that call spends no credits.
- Installing always makes a fresh copy. It never updates or overwrites an earlier install, and later versions do not reach copies already installed.
- Prices are `priceCreditMicros`: 1 credit is 1,000,000 credit micros, so 3 credits is 3000000. A price is a multiple of 10,000 (0.01 credit).

Where each kind installs:

| `kind` | Installs into |
| --- | --- |
| `asset` | The user's personal asset library. Use `add_asset_to_campaign` afterward to place a copy in a campaign (see the `generate-outset-assets` skill) |
| `scene` | An existing campaign where the user is a DM (`destinationCampaignId`) |
| `adventure` | A new campaign that the install creates (`campaignName`) |
| `rules-pack` | An existing campaign (`destinationCampaignId`) |
| `terrain-kit` | An existing campaign, through the terrain kit tools |

## Find and buy

1. Call `search_marketplace_products` with `query`, `kinds` and, for assets, `assetTypes`. Results are `items` with `total`. To page, pass `nextCursor` back as `cursor` with the same filters. There is no price filter: for "free", keep the items whose `priceCreditMicros` is 0. Kind `scene` is a playable scene; asset type `scene` is a single map image.
2. Call `get_marketplace_product` with the item's `id` as `productId`. Read `listingId`, `latestVersionId`, `priceCreditMicros`, `status`, `ownedByCurrentUser` and `includedInDefaultPack`.
3. If `ownedByCurrentUser`, `sellerIsCurrentUser` or `includedInDefaultPack` is true, skip the purchase.
4. Show the user the title, seller, version number and exact price in credits. For a paid product, wait for approval. A free product the user asked for needs no second approval.
5. Call `purchase_marketplace_product` with `listingId` (not the product id), a new UUID v4 `submissionId`, `expectedVersionId` set to `latestVersionId`, and `expectedPriceCreditMicros` set to the approved price.

```json
{
  "listingId": "<listingId>",
  "submissionId": "5f0d2c3a-9b1e-4f7a-8c2d-3e4f5a6b7c8d",
  "expectedVersionId": "<latestVersionId>",
  "expectedPriceCreditMicros": 4500000
}
```

The purchase fails without charging if the seller changed the price or published a new version after your read. Reload the product, show the new price or version, and get approval again with a new `submissionId`. The result reports `alreadyOwned` and `availableCreditMicros`.

## Install

1. Pick the version: `latestVersionId`, or an earlier one from `list_marketplace_product_versions`.
2. Call `preview_marketplace_product_installation` with `productId`, `versionId` and the destination for the kind (table above). Resolve a named campaign to its id with `list_campaign_scenes`.
3. Read `diagnostics`. An entry with `severity` `error` blocks the install. Show the user `contentCounts`, `generatedSceneLabels`, `prerequisiteInstalls`, warnings and the destination.
4. After approval, call `install_marketplace_product` with `productId`, a new UUID v4 `submissionId`, and the preview's `id` as `previewId` and `previewHash`. The preview is valid for 24 hours.
5. Poll `get_marketplace_product_installation` with the returned `id` until `status` is `succeeded`, `failed` or `canceled`. On success, read `destinationCampaignId` and `installedSceneIds`.

Keep the `submissionId`. Repeating the call with the same `submissionId` and input resumes or returns the same install. A new `submissionId` creates a second copy. A failed install keeps the entitlement; fix the reported cause and retry.

Read [installing](references/installing.md) for per-kind detail, rules releases, terrain kits and recovery.

## Publish

Publishing is a fixed sequence: preview, rights, approval, publish, poll.

1. Preview the exact content: `preview_marketplace_product` for a scene or adventure, `preview_marketplace_asset_product` for an asset. Keep `id` and `previewHash`. A preview with `status` `blocked` cannot be published; fix each `error` diagnostic at its source and preview again.
2. Call `get_marketplace_rights_policy`. If `reviewRequired` is true, the seller's rights declaration must be submitted and approved by Outset before publishing.
3. Ask the seller to confirm, in their own words, that they hold the rights to distribute everything in the product. Never answer this for them, and never write a declaration or evidence they did not give you.
4. Show the title, description, price, release notes, cover and every warning, and say what private DM content ships (see publishing). Wait for approval.
5. Call `publish_marketplace_product` with the unchanged `previewId` and `previewHash` and `rightsConfirmed: true`.
6. Poll `get_marketplace_product_publication` until `status` is `succeeded` or `failed`.

Read [publishing](references/publishing.md) before the first publish: arguments for each product kind, cover selection, new versions, price changes, withdrawing and relisting. Read [rights](references/rights.md) when `reviewRequired` is true.

## Recover after lost context

| Lost | Recover with |
| --- | --- |
| Whether a purchase went through | `list_owned_marketplace_products`, or repeat the purchase with the same `submissionId` |
| An installation id | `list_marketplace_product_installations`, optionally with `productId` |
| A publication id | `list_marketplace_product_publications`, optionally with `productId` |
| A terrain kit purchase | `list_owned_terrain_kit_purchases` |
| Your own listings, including withdrawn ones | `list_owned_marketplace_products` with `sellerOnly: true` |

The list tools only read. Then poll the matching get tool. Do not start a new install or publish with a new `submissionId` until you have checked these, or you will create a duplicate copy or a duplicate version.

## Finish

**Verify and report**, by what you did:

- After a purchase: confirm `ownedByCurrentUser` with `get_marketplace_product`. Report the product, version, price paid and remaining credits.
- After an install: confirm `status` `succeeded` with `get_marketplace_product_installation`. Report the destination campaign and scenes, or that the asset is in the personal library.
- After a publish: confirm `status` `succeeded`, then read the product with `get_marketplace_product`. Report `productId`, `versionId`, version number, price and listing status.
- Report every warning the user accepted and anything that is still pending review.
