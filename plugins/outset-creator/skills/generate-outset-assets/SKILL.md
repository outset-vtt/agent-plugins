---
name: generate-outset-assets
description: Draw and compare 2D character or monster concepts, revise the selected image and make a model from approved artwork. Generate, upload, review, fix or install Outset assets, including props, audio and Handouts. Not for map design or scene placement.
---

# Generate Outset assets

Create reusable personal assets in the user's Outset library (3D characters, monsters and props, audio, Handouts, animated loops), review and repair them, and copy them into a campaign.

For “show me three gnolls,” “change the cloak on B,” or “make the model from this drawing,” start with [creature artwork](references/creature-artwork.md). Use the exact image from the chosen revision. Concept work can proceed without a campaign. For 3D work, [match the model to the artwork](references/model-quality.md) and check one finished sample before producing a group.

## Before you start

- Tools: see the table. The main path uses its first three rows.
- Scopes: `assets:read` for reads and previews, `assets:generate` for estimates, paid generation and model-front approval, `assets:write` for edits, uploads and installation. Add `monsters:read` when an item binds monster stats.
- Generating needs no campaign. Adding an asset to one needs membership in it.
- If the Outset tools are missing, read the `use-outset` skill.

Credit amounts are integers in credit micros: 1 credit is 1,000,000 credit micros. Every estimate returns `reservationCreditMicros`; an approved ceiling (`maxEstimatedCreditMicros`) must be at or above it. The expected cost is `expectedCreditMicros` in a batch estimate and `estimatedCreditMicros` in every other estimate. Every `submissionId` is a fresh UUID v4.

## Which tool for which job

| Job | Tools | Read |
| --- | --- | --- |
| Generate characters, monsters, props, audio | `estimate_asset_generation_batch`, `generate_assets`, `get_asset_generation_batch` | below |
| Approve a generated creature's facing | `preview_asset_model_front`, `approve_asset_model_front` | below |
| Copy an asset into a campaign | `add_asset_to_campaign`, `get_asset_installation` | below |
| Review a reference image; find or retry a job | `get_asset_generation_job`, `view_creator_image_preview`, `approve_asset_reference`, `retry_asset_generation_job` | [reference review and jobs](references/reference-review-and-jobs.md) |
| Make a Handout; animate a saved image | `generate_handout`, `derive_asset_handout`, `generate_ambient_loop`, `review_ambient_loop` | [Handouts and loops](references/handouts-and-loops.md) |
| Restyle a saved image | `enhance_asset_image`, `apply_asset_image_enhancement` | [image enhancement](references/image-enhancement.md) |
| Upload the user's own file; render a model thumbnail | `prepare_creator_asset_upload`, `preview_asset_snapshot`, `save_asset_snapshot` | [uploads and thumbnails](references/uploads-and-thumbnails.md) |
| Rename, archive, fix facing, grounding, size or light position, restore a version, update monster rules | `rename_asset`, `apply_asset_model_alignment`, `restore_asset_version` | [library housekeeping](references/library-housekeeping.md) |

## Plan the batch

1. Call `list_asset_library` (filter by `query`, `type` or `status`) and `list_asset_generation_batches`. Resume existing work instead of paying twice.
2. Write one item per asset. Use `kind` `character`, `monster`, `prop`, `music`, `atmosphere` or `sfx`. Do not use `handout`, `ambient-loop` or `scene`: Handouts and loops have their own tools (see the table) and scenes belong to `build-outset-scenes`. `item` and `illustration` items pause for reference review (see that reference).
3. Give each item an `itemKey` (1 to 80 letters, digits, `.`, `_`, `-`), such as `monster.marsh-goblin`. Estimates, polling, review and retry address the item by this key.
4. Write the `prompt` for a reusable subject: build and body proportions, materials, silhouette, style.
5. For audio kinds only: `durationSeconds` is 3 to 600 for `music` and 0.5 to 30 for `atmosphere` and `sfx`; `promptInfluence` does not apply to `music`; `atmosphere` and `sfx` prompts are limited to 450 characters.
6. To give a monster built-in SRD 5.2.1 stats, set `monsterStatBlock` to `{ "stableSrdId": "<id>" }`. Find the id with `list_monster_compendium_entries` on any of the user's campaigns with `packId: "dnd-srd-5-2-1-monsters"`: each entry's `id` is a `stableSrdId`. With no campaign, try the SRD name in lowercase with hyphens; the free estimate confirms or rejects it. The `packId` and `entryId` form is rejected here, so homebrew stats cannot be bound. Omit the field for a visual with no stats.
7. A batch holds 1 to 25 items.

## Estimate, approve, submit

1. Call `estimate_asset_generation_batch` with the exact items. It returns `expectedCreditMicros` and `reservationCreditMicros` per item and in total, `availableCreditMicros`, `sufficientCredits`, `warnings`, and each bound monster's `label`.
2. Show the user the prompts, expected cost, reservation, balance and warnings. Check each monster label is the intended creature; when the SRD has no exact match, let the user pick the closest entry or none. A warning blocks submission until the item is fixed.
3. Get approval for these items and a ceiling. Any changed item needs a new estimate.
4. Call `generate_assets` with the same items, a `submissionId` and the approved `maxEstimatedCreditMicros`. The server rejects a ceiling below its current reservation and a balance below it.
5. If the response is lost, call again with the same `submissionId` and items.

```json
{
  "submissionId": "7b0d6c1e-3f0a-4c55-9a51-2f6f1f1f7a10",
  "maxEstimatedCreditMicros": 2400000,
  "items": [
    {
      "itemKey": "monster.marsh-goblin",
      "kind": "monster",
      "prompt": "Wiry goblin scout, short legs, long arms, oversized ears, patched leather jerkin, rusty short blade held low, full body, neutral standing pose, painterly fantasy realism",
      "monsterStatBlock": { "stableSrdId": "goblin-warrior" }
    },
    {
      "itemKey": "atmosphere.flooded-chapel",
      "kind": "atmosphere",
      "prompt": "Flooded stone chapel, slow water drips, distant wind, no music, no voices",
      "durationSeconds": 24,
      "loop": true,
      "promptInfluence": 0.75
    }
  ]
}
```

## Poll and review

Call `get_asset_generation_batch` with the returned `id` as `batchId`.

- Batch `queued` and `running` are not finished. `completed`, `completed_with_errors` and `failed` are terminal.
- Item `queued` and `generating` are in progress. `ready` is success and carries `libraryItemId`. `failed` carries `error`.
- For a creature in `reviewing`, inspect the job and item's review fields. A pending reference revision goes to [reference review](references/reference-review-and-jobs.md). A ready model awaiting facing goes through the free front check below.

For a model awaiting its front check:

1. Call `preview_asset_model_front` with `batchId` and `itemKey`. It returns a PNG contact sheet of the model at the current, 0, 90, 180 and 270 degree offsets, plus `artifactId` and `candidateOffsetsDegrees`.
2. Pick the candidate where the creature faces the viewer. If none does, call again with your own `candidateOffsetsDegrees` (1 to 8 unique whole degrees, 0 to 359).
3. Call `approve_asset_model_front` with `batchId`, `itemKey`, the returned `artifactId`, the same `candidateOffsetsDegrees` in the same order, and the chosen one as `modelFrontOffsetDegrees`.
4. If the server reports a stale artifact, preview again. Then poll until the item is `ready`.

## Recover failures

- On `completed_with_errors`, keep the ready items and report each failed `itemKey` with its `error`.
- Price only the failed item keys with `estimate_asset_generation_items_retry`. Show the quote and obtain approval for that retry. Pass the selected keys and approved `maxEstimatedCreditMicros` to `retry_asset_generation_items`. Preserve ready siblings.
- A resubmission under a new `submissionId` generates and charges every item again.

## Add to a campaign when asked

1. Resolve the campaign id with `list_campaign_scenes` (scope `scenes:read`). The user must be a member of the campaign.
2. Call `add_asset_to_campaign` with a `submissionId`, the `libraryItemId` and the `campaignId`.
3. For a Handout, the result has `kind: "handout"` and a `handoutId`. It is ready in the campaign's private Handouts. If a Location attachment was requested, verify it points to that ID. A player reveal needs a separate request naming the audience.
4. For models, audio and uploaded maps, poll `get_asset_installation` with the returned installation id. A ready copy has a `targetCollectionItemId`. Keep the personal master on failure and recover the installation.

The copy then appears in `list_scene_build_inputs` for the user who added it; audio carries the tag `audio` and its kind, such as `sfx`. Placing it on a map is `build-outset-scenes`. Sound cues are `script-outset-encounters`.

## Finish

**Verify.** Read the terminal batch and the campaign copy or Handout ID appropriate to the asset.

**Report.** Give the batch, ready library items, failed keys and any campaign delivery. Use the batch's settled `creditCharge` for actual spend. Job and item charges itemize that total. Report a pending, failed or unavailable charge by status.
