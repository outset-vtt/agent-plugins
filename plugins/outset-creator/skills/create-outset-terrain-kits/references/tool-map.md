# Terrain kit tool map

Every terrain creator tool, grouped by job. "Paid" tools need an approved estimate and a `maxEstimatedCreditMicros` ceiling, except `approve_terrain_references`, which takes no ceiling: show the "3D asset generation" entry of `estimate_terrain_generation` first.

## Contents

- Read and plan
- Draft
- Guided artifacts
- Piece generation and references
- Preview and piece review
- Repair
- Deliver
- Marketplace kits from other creators

## Read and plan

| Job | Tool | Notes |
| --- | --- | --- |
| Read template ids, heights and resolved sizes | `get_terrain_creator_catalog` | Pass a `generationProfile` to see exact sizes, door apertures and stairs. |
| Resolve a selection into pieces and components | `plan_terrain_kit` | Free. Adds required pieces. Returns `templateCatalogId`. |
| Find your kits | `list_terrain_kit_drafts` | Includes archived kits. Filter by name with `query`; page with `cursor`. |
| Read one kit in full | `get_terrain_kit_draft` | The only read that confirms a write. Returns `draft`, `pieces`, `guidedArtifacts`, `batches`, `generationItems`, `assets`, `validationReports`, `generation` (each component's `method`), `nextActions` (generic hints) and `activitySummary`. |
| See an image | `view_terrain_reference` | `kind: "guided"` with a guided artifact id, or `kind: "generation"` with a generation item id. |

## Draft

| Job | Tool | Notes |
| --- | --- | --- |
| Create a kit | `create_terrain_kit` | Free. Starts at stage `mock-scene`. |
| Add catalog pieces later | `add_terrain_kit_pieces` | Only after the kit reaches stage `review`. Needs `expectedRevision`. Adds draft rows only; estimate and generate the returned piece ids. |
| Set notes on a piece | `update_terrain_piece_notes` | Omit `notes` to clear them. |
| Rebuild a kit with new materials or heights | `regenerate_terrain_kit` | Free. Creates a separate draft; the source is untouched. |
| Archive or restore | `archive_terrain_kit`, `unarchive_terrain_kit` | Archive is refused while work is active. |

## Guided artifacts

| Job | Tool | Paid |
| --- | --- | --- |
| Estimate one image | `estimate_terrain_guided_artifact` | No |
| Generate one image | `generate_terrain_guided_artifact` | Yes |
| Estimate what approval will start | `estimate_terrain_guided_approval` | No |
| Approve and start the next stage | `approve_terrain_guided_artifacts` | Yes |
| Reject with change notes | `reject_terrain_guided_artifact` | No |
| Continue after a credit shortfall | `resume_terrain_guided_generation` | Yes |

`kind` is one of `mock-scene`, `master-board`, `floor-master`, `wall-master`, `grass-master`, `path-master`, `road-master`.

## Piece generation and references

| Job | Tool | Paid |
| --- | --- | --- |
| Estimate selected pieces (reference plus model) | `estimate_terrain_generation` | No |
| Generate selected pieces | `generate_terrain_pieces` | Yes |
| Approve 2D references and start models | `approve_terrain_references` | Yes, no ceiling |
| Reject a 2D reference | `reject_terrain_reference` | No |
| Estimate a replacement reference | `estimate_terrain_reference_regeneration` | No |
| Generate a replacement reference | `regenerate_terrain_reference` | Yes |

## Preview and piece review

| Job | Tool | Notes |
| --- | --- | --- |
| Render the kit or selected pieces | `preview_terrain_kit` | Free, read-only. |
| Approve the piece you just inspected | `approve_terrain_piece_preview` | Free. Echo the exact preview input and `previewId`. |
| Approve or reject by asset ids | `review_terrain_piece` | Free. Use it to reject, or when you inspected the models another way. |

## Repair

| Job | Tool | Paid |
| --- | --- | --- |
| Estimate retry of a failed item | `estimate_terrain_generation_retry` | No |
| Retry a failed item | `retry_terrain_generation_item` | Yes |
| Estimate a rebuild of selected components | `estimate_terrain_model_regeneration` | No |
| Rebuild selected components | `regenerate_terrain_models` | Yes |

## Deliver

| Job | Tool | Notes |
| --- | --- | --- |
| Preview a private installation | `preview_private_terrain_installation` | Returns `previewHash`, `pieceCount`, `assetCount`. |
| Install privately into a campaign | `install_private_terrain_kit` | No credits, no publication. |
| Prepare publication | `preview_terrain_publication` | Returns the draft id as `id` and a `previewHash`. |
| Read the rights policy | `get_marketplace_rights_policy` | `reviewRequired` decides whether a declaration is needed. |
| Submit a rights declaration | `submit_terrain_rights` | Only when review is required. The declaration comes from the user. |
| Publish to the Marketplace | `publish_terrain_kit` | Needs explicit user approval of price and rights. |

## Marketplace kits from other creators

`list_marketplace_terrain_kits`, `list_owned_terrain_kit_purchases`, `purchase_terrain_kit` and `install_terrain_kit` browse, buy and install published kits. They belong to the `use-outset-marketplace` skill. The one use here: after you publish, `list_marketplace_terrain_kits` with `sellerOnly: true` confirms your listing, and `install_terrain_kit` installs your own published kit into a campaign without a purchase.
