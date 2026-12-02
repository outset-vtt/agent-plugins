# Handouts and ambient loops

Read this to make a Handout (a picture, letter, price list, clue or short animation the DM shows to players) or to animate a saved still image.

## Contents

- Generate a Handout
- Make a Handout from an existing asset
- Getting a Handout into a campaign
- Animate a saved still
- Review a loop
- Failures

## Generate a Handout

A Handout is a personal asset of type `handout`. It is never placed on a map. Generating one does not show anything to players.

1. If the Handout carries text (prices, names, a letter), read the source first and put the exact wording in the prompt. Include only what players are allowed to see.
2. Choose `output`: `image` for a still, `animated` for a still that is then animated into a loop. Choose `category`: `artwork`, `maps-clues`, `characters`, `cinematics` or `other`.
3. Call `estimate_handout_generation`. For `animated` the estimate covers the image and the animation.
4. Show the prompt, estimate and reservation. Get approval for a ceiling.
5. Call `generate_handout` with the same fields, a fresh UUID v4 `submissionId` and the ceiling:

```json
{
  "prompt": "Weathered parchment price list for a village smithy, hand-inked, headed 'Brannoc's Forge'. Rows exactly: Dagger 2 gp; Shortsword 10 gp; Shield 10 gp; Chain shirt 50 gp. Large legible lettering, wide margins, no other text.",
  "title": "Brannoc's Forge price list",
  "caption": "Posted beside the forge door.",
  "category": "maps-clues",
  "output": "image",
  "submissionId": "3d0f5f0a-6c1b-4e0e-8f43-9a4f0d2f6b21",
  "maxEstimatedCreditMicros": 400000
}
```

6. Poll `get_asset_generation_job` with the returned job `id` as `jobId` until `status` is `awaiting_review`.
7. View the image with `view_creator_image_preview` and check every label and number against the source. Generated text is often wrong; a good-looking image is not a text check. Refine or approve as described in [reference review and jobs](reference-review-and-jobs.md).
8. Approving a still completes the Handout: poll the job to `ready` and read `resultLibraryItemId`.
9. Approving an `animated` Handout spends credits on the animation. The approval returns the still's job, which becomes `ready`; the still is archived and a separate job of `kind` `ambient-loop` starts. Find that job with `list_asset_generation_jobs`: its `ambientLoop.source.libraryItemId` equals the still job's `resultLibraryItemId`. Follow "Review a loop" below. The Handout exists only after the loop is accepted. If the still's job carries an `error` after approval, the animation did not start and the still remains in the library as an unarchived illustration; report the error.

## Make a Handout from an existing asset

`derive_asset_handout` copies an owned illustration or video into a new Handout without changing the source. It is free.

- `sourceLibraryItemId` and `sourceLibraryRevisionId`: the source item and its `currentRevisionId` from `get_asset_library_item`.
- `playback`: `still` for an image source. For a video source use `loop` or `once`; `still` is rejected. A source that is already an ambient loop always becomes `loop`.
- `title`, `category`, optional `caption`, and a fresh UUID v4 `submissionId`.

To turn the user's own file into a Handout, upload it with a `handout` target; see [uploads and thumbnails](uploads-and-thumbnails.md).

## Getting a Handout into a campaign

`add_asset_to_campaign` rejects Handouts and illustrations. A DM adds a Handout to a campaign in the app: Creator Studio, My assets, open the Handout, **Add to Handouts**. Tell the user this step is theirs and report the Handout's `libraryItemId` and title. A Handout in a campaign stays private to the DM until the DM reveals it.

## Animate a saved still

An ambient loop is a muted 8 second, 24 frames per second animation of a still image, with small local motion and no camera movement. It is saved as a new asset; the source image is unchanged.

Source rules: the `image` file of a saved asset, or the `mapImage` file of a prepared map. PNG, JPEG or WebP, at most 25 MiB and 4096 pixels on either edge. Animating a map keeps its grid and map data.

1. Read the source with `get_asset_library_item`. Keep its id and `currentRevisionId`.
2. Choose options. `preset` is `subtle` or `normal`. `enabledMotionGroups` is any of `people`, `fire-light`, `weather-atmosphere`. `durationSeconds` is always 8 and `frameRate` always 24.
3. Call `estimate_ambient_loop`, show the estimate, and get approval for a ceiling.
4. Call `generate_ambient_loop` with the same `source` and `options`:

```json
{
  "source": {
    "schemaVersion": 1,
    "kind": "library-revision",
    "libraryItemId": "<library item id>",
    "revisionId": "<currentRevisionId>",
    "fileKey": "image"
  },
  "options": {
    "schemaVersion": 1,
    "preset": "subtle",
    "enabledMotionGroups": ["fire-light", "weather-atmosphere"],
    "durationSeconds": 8,
    "frameRate": 24
  },
  "submissionId": "c1a7e4d2-58b3-4f6e-a9d0-7e2b1c3d4f50",
  "maxEstimatedCreditMicros": 900000
}
```

5. Poll `get_asset_generation_job` with the returned job `id`. `ambientLoop.stage` moves through `planning` and `rendering` to `motion_review`, where `status` is `awaiting_review`.

## Review a loop

Nothing is saved until the preview is accepted.

1. Read the job. Keep `ambientLoop.previewRevision`. `ambientLoop.preview` holds `videoMp4Url` and `videoWebmUrl`. They are paths on the Outset site that load only in a browser signed in to the user's Outset account, and no tool returns the video inline. Ask the user to watch the preview in Creator Studio and tell you the decision.
2. Choose an action:
   - `accept`: save the loop as an asset. Free.
   - `cancel`: discard the preview. Free. Credits already spent are not returned.
   - `rerender`: render again from the same motion plan, optionally with new `options`. Paid.
   - `reanalyze`: plan the motion again and render. Paid.
3. For `rerender` and `reanalyze`, call `estimate_ambient_loop_action` with the action and options, and get approval for the ceiling.
4. Call `review_ambient_loop` with `jobId`, `expectedPreviewRevision`, `action`, a fresh UUID v4 `idempotencyId` and `maxEstimatedCreditMicros` (`0` for `accept` and `cancel`). Paid actions also need the `assets:generate` scope.
5. After `accept`, the stage is `publishing`; poll the job to `ready` and read `resultLibraryItemId`. After a paid action, poll back to `motion_review` and review the new `previewRevision`.

Repeat a lost `review_ambient_loop` call with the same `idempotencyId` and input; it returns the first result.

## Failures

- "The loop preview changed": read the job again and use the current `previewRevision`.
- Rendering at capacity: the account or the service already has loops in progress. Wait, then submit again with the same `submissionId`.
- "Ambient loop generation is not enabled.": this server has animation turned off. `generate_ambient_loop` answers with this error and creates no job; an animated Handout stops after its still as described in step 9. The estimate tools do not report it. Tell the user; do not retry.
- A preview left unreviewed expires after seven days.
- A failed job: see the retry steps in [reference review and jobs](reference-review-and-jobs.md).
