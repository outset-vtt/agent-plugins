# Briefings

Read this when the DM gives you a video to attach to the campaign or to a scene.

A briefing is a short video only DMs can watch. A campaign has at most one overview briefing and each scene at most one. Players never see a briefing. Set one only from a video the DM supplies: MP4 with H.264 and AAC, or WebM; up to 5 minutes, 50 MiB and 1920x1080.

## Set a briefing

1. Upload the video as a personal Handout. Call `prepare_creator_asset_upload` (scope `assets:write`) with a fresh UUID v4 `submissionId`, the file's `fileName`, `mimeType`, exact `byteLength` and lowercase hex `sha256`, and this target:

```json
{ "kind": "handout", "title": "Running the goblin cave", "category": "cinematics", "playback": "once" }
```

2. PUT the file bytes to the returned `uploadUrl` with the returned `Content-Type` header before `expiresAt`. The PUT response is JSON with the saved `item`. Keep `item.id` (the `libraryItemId`) and `item.currentRevisionId` (the `libraryRevisionId`).
3. Call `get_campaign_briefings`. An existing briefing carries an integer `revision`: `overview.revision` for the campaign, `scenes[].briefing.revision` for a scene.
4. Call `set_campaign_briefing`:

```json
{
  "campaignId": "<campaignId>",
  "target": { "kind": "scene", "sceneId": "<sceneId>" },
  "briefing": {
    "title": "Running the flooded cellar",
    "summary": "Where the warden waits and how the water rises.",
    "source": { "libraryItemId": "<item.id>", "libraryRevisionId": "<item.currentRevisionId>" }
  }
}
```

Use `{ "kind": "campaign" }` as the target for the overview.

## Change or remove

- Pass the `revision` you read as `expectedRevision` whenever a briefing already exists. A stale revision is a conflict; read again.
- Omit `source` to retitle and keep the current video.
- `"briefing": null` removes the briefing. Do that only when the DM asks.

The video is copied into the campaign as media only DMs can open. It does not become a campaign Handout and cannot be shown to players. Later edits to the personal Handout do not change the briefing.

Confirm with `get_campaign_briefings` and [review the attached copy](briefing-review.md).
