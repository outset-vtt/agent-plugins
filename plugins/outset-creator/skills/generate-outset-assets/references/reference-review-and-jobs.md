# Reference review and job recovery

Read this when a generation job waits on a reference image, when you need to find unfinished work, or when one job failed and you want to retry it outside its batch.

## Jobs

Every generated or uploaded asset has one generation job. A batch item points to its job through `generationJobId`. Handout, loop and upload tools return the job directly.

| Tool | Use |
| --- | --- |
| `list_asset_generation_jobs` | Page all jobs on the account, including ones started in the browser. Filter `status` to find unfinished work. Follow `nextCursor`. |
| `get_asset_generation_job` | Read one job: `status`, `revision`, `referenceImageRevision`, `resultLibraryItemId`, `error`, and loop state under `ambientLoop`. |
| `list_asset_generation_batches` | Recover batch ids. Then read each with `get_asset_generation_batch`. |

Job `status` values: `queued`, `generating`, `awaiting_review`, `canceled`, `ready`, `failed`. `ready`, `failed` and `canceled` are terminal. `awaiting_review` means the job is paused until you act.

A job carries three different revision numbers. Send the one each tool asks for:

- `referenceImageRevision` identifies the reference image under review. The reference tools take it as `expectedRevision`.
- `revision` identifies the job record. The retry tools take it as `expectedRevision`.
- `ambientLoop.previewRevision` identifies a loop preview. The loop review tools take it as `expectedPreviewRevision`.

## Reference review

For a finished full-body character or monster, put the chosen drawing on the batch item as `referenceImage` with `use: "model-ready"`, the image's MIME type and its file bytes in standard base64. Use those same bytes for the estimate and submission. A request to change a drawing calls for another 2D revision. Once the user accepts it, staging the model-ready reference pauses before any model spend. Compare the staged image to the accepted one. Quote the model at that revision and proceed if its current price plus actual spend fits the authorized total. The earlier model estimate and this quote price the same model.

Keep the original. Each inline image can carry 2 MiB of file bytes; the images together can carry 2.5 MiB and the whole JSON request including base64 must fit 4 MiB. For an oversized sRGB drawing, try a separate lossless WebP. Verify the displayed dimensions, color profile and every decoded RGBA pixel against the original. A resize, crop or lossy copy needs visual approval. If the exact copy still exceeds the limit, ask for a smaller lossless export or show the proposed visual change.

Use plain base64 without line breaks or a data URL prefix. Match the estimate item's `referenceImage.sha256` to the bytes you will send. Compare the staged preview's pixels against the accepted drawing, since the stored preview is a PNG and may have a different file hash.

Scene, item and illustration jobs (including Handouts) generate a reference image first and stop in `awaiting_review`. Nothing further happens until the image is approved, refined or canceled. In a batch, such an item shows `generating` while its job waits; read the job to see the real state.

1. Call `get_asset_generation_job` and keep `referenceImageRevision`.
2. Call `view_creator_image_preview` with `kind: "reference"`, the `jobId` and that revision as `expectedRevision`. It returns the actual image inline. Check it against the request. For text-bearing images, compare every word and number with the source.
3. Decide with the user: approve, refine or cancel.

### Approve

1. Call `estimate_asset_reference_action` with `action: "approve"`. Approval is free for an item image and for a still illustration or Handout. It costs credits when it starts more work: a character, monster or item model, a scene world, or the animation of an animated Handout.
2. Show `estimatedCreditMicros` and `reservationCreditMicros`. Get approval for a ceiling at or above the reservation.
3. Call `approve_asset_reference`:

```json
{
  "jobId": "<job id>",
  "expectedRevision": 2,
  "maxEstimatedCreditMicros": 0
}
```

Use `0` only when the estimate's reservation is 0. Then poll the job to `ready`, or to the loop review for an animated Handout.

### Refine

1. Write short correction notes (up to 2,000 characters) that say what to change and what to keep.
2. Call `estimate_asset_reference_action` with `action: "refine"` and the notes as `refinementPrompt`. Refinement is paid.
3. After approval of the ceiling, call `refine_asset_reference` with the same `refinementPrompt`, a fresh UUID v4 `refinementId` and the ceiling.
4. Poll the job. When it returns to `awaiting_review` it has a new `referenceImageRevision`. View the new image before deciding again. Never approve a revision you have not viewed.

### Cancel

`cancel_asset_reference_review` ends the review at the exact `expectedRevision`. The job becomes `canceled`. Credits already spent on the image are not returned.

### Stale revision

If a tool answers that the preview or reference changed, someone acted on the job since you read it. Read the job again, view the current image, and redo the estimate.

## Retry one failed job

Use this for a job that is not in a batch, or to see a retry cost for a failed batch item.

1. Read the job. It must be `failed`. Keep `revision`.
2. Call `estimate_asset_generation_retry` with `jobId` and `expectedRevision`.
3. Show the estimate and the job's `error`. Get approval for the ceiling.
4. Call `retry_asset_generation_job` with the same `jobId`, `expectedRevision` and `maxEstimatedCreditMicros`.
5. Poll the job to a terminal status.

A retry reuses what the job already holds: an approved reference image, a finished asset and an open reference review are kept. A creature whose automatic reference attempts were all rejected starts from a fresh image.

For failed batch items, prefer `retry_asset_generation_items` so the batch record stays accurate. Both tools retry the same underlying job, so never call both for one failure.

If the `error` says the generation provider refused the account or billing, retrying will fail again. Report it to the user instead.

## Finding lost work

- Lost a response from a paid call: repeat the call with the same submission id and the same input. It returns the existing job or batch.
- Lost the id: `list_asset_generation_jobs` with `status` `awaiting_review` or `generating`, or `list_asset_generation_batches`.
- A job is `ready` but you do not know the asset: `resultLibraryItemId` is the id for `get_asset_library_item`.
