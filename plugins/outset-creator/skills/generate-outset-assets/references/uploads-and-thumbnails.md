# Uploads and thumbnails

Read this to put the user's own file into their Outset library, or to render or replace a model's thumbnail. Everything here is free.

## Upload a file

File bytes do not travel through MCP. `prepare_creator_asset_upload` returns a signed address, and you send the file to it with one HTTP PUT from the machine that holds the file.

### What can be uploaded

| `target.kind` | File | Size limit | Target fields |
| --- | --- | --- | --- |
| `character` | `.glb` model | 100 MiB | `name` |
| `monster` | `.glb` model | 100 MiB | `name`, optional `monsterStatBlock` with `stableSrdId` (needs `monsters:read`) |
| `prop` | `.glb` model | 100 MiB | `name` |
| `terrain` | `.glb` model | 100 MiB | `name` |
| `audio` | MP3, WAV, OGG, WebM, AAC or M4A, FLAC | 50 MiB | `name`, `audioKind` (`music`, `atmosphere`, `sfx`), optional `loop`, `uploadRightsConfirmed: true` |
| `handout` | PNG, JPEG, WebP, GIF, MP4 (H.264, optional AAC audio) or WebM (VP8 or VP9, optional Opus or Vorbis audio); video up to 5 minutes | 25 MiB image, 50 MiB video | `title`, `category`, `playback` (`still`, `loop`, `once`; a video needs `loop` or `once`), optional `caption` |
| `thumbnail` | image for an existing 3D or audio asset (PNG, JPEG or WebP for audio) | 5 MiB | `libraryItemId`, `expectedCurrentRevisionId` |

The response field `maxBytes` states the limit the server applied.

Send the file's real MIME type as `mimeType`: `model/gltf-binary` for a `.glb`; for audio `audio/mpeg`, `audio/wav`, `audio/ogg`, `audio/webm`, `audio/aac`, `audio/mp4` or `audio/flac`; for a Handout `image/png`, `image/jpeg`, `image/webp`, `image/gif`, `video/mp4` or `video/webm`. `submissionId` is a fresh UUID version 4.

`uploadRightsConfirmed` must come from the user. Ask "Do you have the right to upload and use this audio?" and send `true` only after a yes. Do not answer for them.

### Steps

1. Compute the file's exact byte length and its SHA-256 as 64 lowercase hex characters.
2. Call `prepare_creator_asset_upload`:

```json
{
  "submissionId": "5a1c9d7e-2b4f-4a6c-9e8d-0f1a2b3c4d5e",
  "fileName": "iron-brazier.glb",
  "mimeType": "model/gltf-binary",
  "byteLength": 1843200,
  "sha256": "0f4c1e6a9b2d7c38e5a1f0b3d6c9e2a7b4d1f8c5e2a9b6d3f0c7e4a1b8d5c2f9",
  "target": { "kind": "prop", "name": "Iron brazier" }
}
```

3. The result has `uploadUrl`, `method` (`PUT`), `headers` with the `Content-Type` to send, and `expiresAt` (ten minutes after the call).
4. PUT the raw file bytes to `uploadUrl` with exactly that `Content-Type` header. Send no `Authorization` header; the address carries the permission. For example:

```sh
curl -X PUT -H "Content-Type: model/gltf-binary" --data-binary @iron-brazier.glb "<uploadUrl>"
```

5. The PUT answers HTTP 201 with JSON holding `item` (the saved library item) and `job`. Keep `item.id` and `item.currentRevisionId`.
6. Confirm with `get_asset_library_item`.

The signed address is the only credential for the upload. Do not print it in messages to the user or save it in files.

### Failures

- Bytes, type or checksum do not match: the file changed after you hashed it, or the header differs from `mimeType`. Hash again and prepare again.
- Lease invalid or expired: more than ten minutes passed. Call `prepare_creator_asset_upload` again with the same `submissionId` and input, then PUT.
- Lost PUT response for a new asset: repeat prepare and PUT with the same `submissionId`. The server returns the same asset instead of making a second one. You can also find it with `list_asset_generation_jobs` or `list_asset_library` (filter `source`).
- Lost PUT response for a thumbnail: read the item. If `currentRevisionId` changed, the thumbnail was saved. Repeating with the old revision is rejected, so it cannot be applied twice.
- Model rejected: the file must be a binary glTF with the `.glb` extension.

### After a model upload

An uploaded model has no automatic facing or thumbnail review. Check it:

1. Render it with `preview_asset_snapshot` (below).
2. If it faces the wrong way, sinks into the ground or is the wrong size, fix it with the alignment tools in [library housekeeping](library-housekeeping.md).
3. Add it to a campaign with `add_asset_to_campaign` when asked. Modular terrain kits are authored with the `create-outset-terrain-kits` skill.

An uploaded video Handout with `playback: "once"` is also the source that `set_campaign_briefing` takes for a campaign briefing video.

## Model thumbnails

These three tools work on any ready personal asset that has a 3D model, including uploads. They need no batch.

1. Read the asset with `get_asset_library_item` and keep `currentRevisionId`.
2. `view_asset_snapshot` shows the current thumbnail and its saved camera settings. Null settings mean the thumbnail came from a browser capture or an uploaded image.
3. `preview_asset_snapshot` renders a new 512 by 512 PNG and returns `previewId` and the full `settings` used. Omit `settings` to reuse the saved ones or the defaults. To change the framing send any of:

| Setting | Range | Default | Meaning |
| --- | --- | --- | --- |
| `azimuthDegrees` | 0 to 359 | 25 | Camera angle around the model, measured from its saved front |
| `elevationDegrees` | -80 to 80 | 15 | Camera height angle |
| `zoom` | 0.5 to 2 | 1 | Above 1 enlarges the subject |
| `panX`, `panY` | -0.5 to 0.5 | 0 | Positive moves the camera target right or up |
| `backgroundColor` | `#rrggbb` | | Background fill |

4. If the result says the render is queued or still rendering, call again with the same input. The same render is reused, not started again.
5. Look at the PNG. When it is right, call `save_asset_snapshot` with the same `libraryItemId` and `expectedCurrentRevisionId`, the returned `previewId`, and the complete returned `settings`:

```json
{
  "libraryItemId": "<library item id>",
  "expectedCurrentRevisionId": "<currentRevisionId>",
  "previewId": "asset-snapshot-50d858e0985ecc7f60418aaf0cc5ab587f42c2570a884095a9e8ccacd0f6545c",
  "settings": { "azimuthDegrees": 40, "elevationDegrees": 20, "zoom": 1.2, "panX": 0, "panY": 0.05, "backgroundColor": "#1b1f2a" }
}
```

6. The save returns the asset with a new `currentRevisionId`. Call `view_asset_snapshot` with it to confirm.

If the save response is lost, read the asset and view its snapshot before saving again. A second save against the old revision is rejected. A finished preview can be saved for six hours; after that, or after any other edit to the asset, preview again.

A saved thumbnail changes the personal asset only. Campaign copies made earlier keep their old thumbnail, and new copies get the new one. A Marketplace listing changes only when the new revision is published; see `use-outset-marketplace`.

Saving a thumbnail does not approve a pending model-front review and does not change which way the model faces.
