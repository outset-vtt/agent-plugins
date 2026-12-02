# Install, publish, archive and regenerate

Read this when the pieces are approved and the user wants to use the kit, sell it, retire it, or rebuild it with different materials or heights.

## Contents

- When a kit is ready to deliver
- Private installation into a campaign
- Publication
- Archive and restore
- Regenerate a kit as a new draft

## When a kit is ready to deliver

Private installation and publication share the same gate. The server refuses both until:

- the draft is not archived;
- `draft.guidedStage` is `review`, which it reaches when every required piece has `reviewStatus` `approved`;
- no required piece has an unfinished component rebuild;
- every accepted component is a ready, validated asset.

Optional pieces do not block delivery. Only approved pieces are included, so an optional piece left unapproved is missing from the installed or published kit. Tell the user which pieces will be left out.

Both paths take a snapshot. Later changes to the draft do not reach an installed or published copy.

## Private installation into a campaign

Use this when the kit is for the user's own table. It spends no credits, publishes nothing and needs no rights review. The user must be a DM of the target campaign.

1. Resolve the campaign id with `list_campaign_scenes`, which also returns the user's role. Do not guess the id from a name.
2. Call `preview_private_terrain_installation` with `draftId` and `campaignId`. It returns `previewHash`, `pieceCount` and `assetCount`. Show the counts and the campaign.
3. Call `install_private_terrain_kit` with the same `draftId` and `campaignId`, that `previewHash`, and a new `submissionId`.
4. Confirm the returned `installationId`.

```json
{ "tool": "install_private_terrain_kit",
  "arguments": {
    "draftId": "terrain-kit-draft-0b6f6c1e-3f0a-4a52-8a0e-5d7c9a1b2c3d",
    "campaignId": "campaign-7f3a",
    "previewHash": "9b1d6c0e4f2a7b8c5d3e1f0a9b8c7d6e5f4a3b2c1d0e9f8a7b6c5d4e3f2a1b0c",
    "submissionId": "2c9f4b7a-1d3e-4f60-8a2b-6e5d4c3b2a19" } }
```

Submission id rules matter here:

- Repeating the identical request returns the same installation. Use this to recover from a lost response.
- A new `submissionId` installs a second, separate copy of the kit in the campaign. Do not generate a new id to retry.
- Reusing an id with a different draft, campaign or hash is refused.

If the kit changed after the preview, the install is refused. Preview again and show the new counts.

After installation the pieces are in the campaign's Collection. They appear in `list_scene_build_inputs` with their kit identity, and the `build-outset-scenes` skill places them. Installation does not place anything in a scene.

A draft that is already published cannot be installed privately, because its stage is `published`. Install its listing with `install_terrain_kit` and the `listingId` from `publish_terrain_kit` or from `list_marketplace_terrain_kits` with `sellerOnly: true`; the seller needs no purchase.

## Publication

Publication creates a Marketplace listing that other users can acquire. It is outward-facing and its files are immutable afterwards. The user needs an active seller account. Get explicit approval for the price first.

1. Call `preview_terrain_publication` with `draftId`. It returns `id` (the draft id, used as `previewId`) and `previewHash`.
2. Call `get_marketplace_rights_policy`. It returns `reviewRequired` and `policy`: an object with `policyHash`, `policyVersion` and `policyText`, or null. Besides the publication scopes, this tool needs `scenes:read`, `gm-notes:read`, `traps:read` and `loot:read`.
   - `reviewRequired` false: ask the user to confirm they hold the rights to everything in the kit, then go to step 6. Do not submit a declaration; once one exists for this kit, publication waits for its approval.
   - `reviewRequired` true and `policy` null: the policy is not available yet. Stop and report it.
   - `reviewRequired` true with a policy: show `policyText` and continue.
3. Collect the declaration from the user. Never invent ownership, permissions, attestations or evidence. The declaration object has exactly these keys:
   - `schemaVersion`: `1`.
   - `policyVersion`: `policy.policyVersion`.
   - `creator` and `rightsHolder`: names, as the user states them.
   - `authority`: `"original-rights-holder"` or `"express-platform-license"`.
   - `licenseText`: the license the user grants. `licenseUrl` is optional and must be HTTPS.
   - `permissions`: all of `platform-gameplay`, `public-display`, `recorded-video`, `livestream`, `vod`, `clips`, `screenshots`, `gameplay-promotional-captures`, `monetized-gameplay-captures`, `campaign-participant-captures`, `platform-hosting-and-delivery`, `platform-technical-processing`.
   - `restrictions`: all of `standalone-extraction`, `standalone-distribution`, `resale`, `buyer-sublicensing`, `model-training`, `standalone-remixing`, `unrelated-products`, `unrelated-advertising`, `endorsements`, `political-campaign-material`, `unrelated-off-platform-media`.
   - `attribution`: `{ "required": false }`, or `{ "required": true, "text": "...", "placement": "description-or-credits" }`.
   - `attestation`: `authorizedForAllComponents`, `grantsPlatformDelivery`, `grantsGameplayCapture`, `acceptsExternalUseRestrictions`, `noConflictingTerms`, `audioRightsCleared`, each `true`. Read each one to the user; set it only on their confirmation.
4. Call `submit_terrain_rights` with `draftId`, `previewId`, `previewHash`, `policy.policyHash` as `policyHash`, `declaration` and `privateEvidence` (the user's supporting statement, kept private, required). It returns `id`, `status` and `revision`. If it fails asking to accept the current publisher agreement, the user must accept that agreement for this kit in the Outset app; no tool does it. Then repeat the call.
5. The submission waits for Outset to approve it. Report the status and stop. No terrain tool reads the review result; publication is refused with "needs an approved rights declaration" until approval, so try step 6 when the user says it was approved.
6. Call `publish_terrain_kit` with `draftId`, the same `previewHash`, a new `submissionId`, `priceCreditMicros` and `rightsConfirmed: true`. `priceCreditMicros` is a whole-cent amount: a multiple of 10000. Use `0` for a free kit.
7. Confirm the returned `listingId`. The draft becomes `published`.

If the draft changed after step 1, steps 4 and 6 are refused with a request to prepare the rights preview again. Start over from step 1; a changed kit needs a new rights submission.

Calling `publish_terrain_kit` again for a kit that is already published returns the existing listing. It does not create a second one.

After publication:

- The kit's files, pieces and notes are locked. Generation, repair and `add_terrain_kit_pieces` are refused. To change content, create a separate draft with `regenerate_terrain_kit` or a new kit, and publish that.
- Buyers acquire and install it through the Marketplace tools. Listing search, purchase and installation of published kits belong to the `use-outset-marketplace` skill.
- Existing installations in campaigns never change when you publish a replacement.

## Archive and restore

`archive_terrain_kit` retires a kit without deleting anything. It is refused while generation is active; wait for `activitySummary.activeWorkItems` to reach 0.

- An archived draft is read-only: no generation, repair, added pieces, installation or publication.
- Archiving a published kit withdraws its Marketplace listing. Existing buyers keep what they acquired, and installed copies keep working. Tell the user the listing will leave the Marketplace before you archive.
- `unarchive_terrain_kit` restores the exact prior status. A kit that was published has its listing reinstated.

Archived kits still appear in `list_terrain_kit_drafts`.

## Regenerate a kit as a new draft

Use `regenerate_terrain_kit` when the user wants the same piece selection with new materials or a different wall height, or wants to move an older kit to shared surfaces. It works on published and archived sources.

```json
{ "tool": "regenerate_terrain_kit",
  "arguments": {
    "sourceDraftId": "terrain-kit-draft-0b6f6c1e-3f0a-4a52-8a0e-5d7c9a1b2c3d",
    "expectedRevision": 7,
    "submissionId": "d4b1a6f2-5c3e-4e7a-9b0d-1f2e3a4b5c6d",
    "name": "Sunken Abbey (tall)",
    "generationProfile": { "schemaVersion": 1, "technique": "shared-surfaces", "height": "tall" } } }
```

What it does:

- Creates a separate draft at stage `mock-scene` with the source's description, style brief, construction profile, piece selection and piece notes.
- Copies no generated assets and no approvals. The new draft goes through every paid stage and review again. Say this before the user agrees.
- Leaves the source draft, its listing, installed copies and scenes untouched.
- Starts no paid work itself.

`expectedRevision` is the source's current `draft.revision`. A stale revision is refused; re-read the source. Repeating the call with the same `submissionId` and arguments returns the same new draft. The same id with different arguments is refused.

Scenes built with the old kit keep the old pieces. Replacing them is scene work for the `build-outset-scenes` skill.
