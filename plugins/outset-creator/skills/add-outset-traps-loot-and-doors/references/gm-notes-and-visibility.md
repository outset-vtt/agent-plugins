# GM notes, reveals and entity visibility

## Contents

- Spatial GM notes
- Note fields
- Worked example: key a room
- Batches
- Reveal and revoke
- Entity visibility
- Failures

## Spatial GM notes

A spatial GM note is a keyed location pinned to the map: the room key for one area. It holds everything the DM needs to run that area. Players cannot read notes, list them, count them or see their pins. Creating, updating, linking and batch-applying a note never shows anything to a player.

Two blocks of a note are written for players: `readAloud` and `handout`. They reach players only through `reveal_spatial_gm_note`, which copies the stored block to an audience you name. No tool sends any other field to a player.

| Tool | Use |
| --- | --- |
| `list_spatial_gm_notes` | Notes in one scene. Optional `query`, `statuses`, `tags`. |
| `get_spatial_gm_note` | One note with its integer `revision`. |
| `upsert_spatial_gm_note` | Create (omit `expectedRevision`) or replace at an exact revision. |
| `remove_spatial_gm_note` | Remove at an exact revision. Existing reveals stay with players. |
| `preview_spatial_gm_note_batch`, `apply_spatial_gm_note_batch` | Many notes in one reviewed change. |
| `list_campaign_members` | `memberId`, `displayName` and `role` (`dm` or `player`) for choosing reveal recipients. |
| `reveal_spatial_gm_note`, `revoke_spatial_gm_reveal` | Deliver or withdraw one block. |

## Note fields

An upsert replaces the whole note. To edit, start from `get_spatial_gm_note` and resend every field.

| Field | Notes |
| --- | --- |
| `schemaVersion`, `coordinateSpace` | Always `2` and `world-v1`. |
| `id`, `sceneId` | You choose `id`. Reuse it to update. |
| `key`, `name` | The room key (`"7"`, `"B2"`) and title. |
| `anchor` | `world`: `worldPoint` `[x, y, z]`, `elevationLevel`, `worldRegion`. Or `entityLocal`: `entityId`, `localPoint`, `heightOffsetWorld`, `localRegion`; the pin then follows that entity when it moves. |
| region | `{ "kind": "point" }`, `{ "kind": "circle", "radius": 15 }` or `{ "kind": "polygon", "points": [[x, z], ...] }`. Polygon points on a world anchor are absolute world X and Z. |
| `readAloud` | Text meant to be read or revealed to players. |
| `handout` | Text handout meant for players. Optional `handoutImage` (`assetId`, `title`, `caption`, `attribution`) or `campaignHandoutId` attach media. |
| `secrets` | The private truth of the room. |
| `checks` | `{ id, label, dc, ability, result }` rows the DM can call for. |
| `creatures`, `treasure`, `developments` | Private free text. |
| `loot` | Optional prepared loot lines. Load the `locationLoot` contract with `get_authoring_payload_schema` first. The DM hands this loot out in the app; no MCP tool delivers it. |
| `links` | `entityIds`, `encounterIds`, `assetIds` (all three required, `[]` if none), optional `trapIds`. Links let the DM jump from the room to its pieces. They reveal nothing. |
| `audioCues` | Optional `{ assetId, cue }` reminders; each `assetId` must also be in `links.assetIds`. |
| `tags`, `status` | `status` is `prepared`, `visited` or `resolved`. |
| `provenance` | `{ "sourceKind": "mcp" }`. |

`readAloud`, `handout`, `secrets`, `creatures`, `treasure` and `developments` are required; send `""` for an empty one. `key` is optional. Put boss tactics in `creatures` and anything else players must not learn in `secrets`. Before creating a note for a room, check `list_spatial_gm_notes` for one with that `key` and update it instead.

## Worked example: key a room

```json
{
  "campaignId": "<campaignId>",
  "note": {
    "schemaVersion": 2,
    "coordinateSpace": "world-v1",
    "id": "note-crypt-7",
    "sceneId": "<crypt sceneId>",
    "key": "7",
    "name": "Treasury of the Ashen Knight",
    "anchor": {
      "kind": "world",
      "worldPoint": [15, 0, -2.5],
      "elevationLevel": 0,
      "worldRegion": { "kind": "circle", "radius": 12 }
    },
    "readAloud": "Dust lies thick on the flagstones. An iron-bound chest sits against the far wall beneath a faded banner.",
    "handout": "",
    "secrets": "The strip of floor in front of the chest fires poison darts. The chest key hangs in room 4.",
    "checks": [
      { "id": "spot-darts", "label": "Notice the dart holes", "dc": 15, "ability": "Perception", "result": "Tiny holes line the west wall at knee height." }
    ],
    "creatures": "",
    "treasure": "120 gp, a potion of healing, the crypt key.",
    "developments": "Opening the chest without the key alerts the wights in room 9.",
    "tags": ["treasure", "trap"],
    "links": {
      "entityIds": ["<chest entityId>"],
      "encounterIds": [],
      "assetIds": [],
      "trapIds": ["trap-crypt-darts"]
    },
    "status": "prepared",
    "provenance": { "sourceKind": "mcp" }
  }
}
```

Send it to `upsert_spatial_gm_note`. Then `get_spatial_gm_note` with `noteId: "note-crypt-7"` and keep the `revision`.

## Batches

For several rooms, use `preview_spatial_gm_note_batch` with `campaignId`, `sceneId`, a UUID v4 `operationId` and `operations`: `{ "kind": "upsert", "note": {...}, "expectedRevision": <omit to create> }` or `{ "kind": "remove", "noteId": "...", "expectedRevision": <revision> }`. The preview returns `baseRevision`, `previewHash`, `changes` and `unchangedNoteIds`. After the user approves, `apply_spatial_gm_note_batch` takes `campaignId`, `operationId`, `baseRevision` and `previewHash` only. Any other note change in the scene between preview and apply makes the preview stale.

## Reveal and revoke

Reveal only when the DM asks, and confirm two things first: which block (`read_aloud` or `handout`) and which audience (all players, or named players).

1. `get_spatial_gm_note` for the current `revision`. Read the block back to the DM if it was edited recently; the server sends the stored text, and you cannot substitute other text.
2. For selected players, `list_campaign_members` and take the `memberId` of each. Recipients must have role `player`.
3. `reveal_spatial_gm_note`:

```json
{
  "campaignId": "<campaignId>",
  "noteId": "note-crypt-7",
  "noteRevision": 1,
  "revealId": "reveal-crypt-7-read-aloud-1",
  "kind": "read_aloud",
  "target": { "kind": "all" }
}
```

For named players: `"target": { "kind": "selected", "memberIds": ["<memberId of Ana>", "<memberId of Tobias>"] }`.

`revealId` is an id you choose. Keep it; it is the only handle for revoking. Reusing it with the same request returns the same receipt. Reusing it with a different block or audience is refused.

`revoke_spatial_gm_reveal` with `campaignId` and `revealId` withdraws the live reveal from every recipient. A revealed handout was also saved to each recipient's journal, and that copy stays until the player removes it. Players have already read a revealed read-aloud. Do not rely on revoke to undo a mistake.

A handout reveal is refused when the note has `campaignHandoutId` set; the DM presents that attached handout from the app instead. A reveal of an empty block is refused.

## Entity visibility

Entity visibility decides which members receive a scene entity at all. A concealed entity is removed from other players' view of the scene, not merely drawn hidden. Fog and line of sight still apply to entities a player is allowed to see.

| Tool | Use |
| --- | --- |
| `conceal_scene_entity` | Hide one entity from everyone but the DM (`gmOnly`), or show it only to chosen players (`selectedMembers`). |
| `reveal_scene_entity` | Return one entity to everyone. |
| `set_scene_entity_visibility_batch` | Up to 500 mixed changes. Every change is checked before any is written, so one stale revision or unknown member rejects the whole batch. |

Each call needs the entity's visibility revision as integer `expectedRevision`: `visibility.revision` on that entity in `get_scene` `entities`. It is separate from the scene `revision`. An entity that has never had its visibility changed is at revision 1, and each change adds 1.

Conceal a statue that hides a passage, but keep it solid for players:

```json
{
  "campaignId": "<campaignId>",
  "sceneId": "<crypt sceneId>",
  "entityId": "<statue entityId>",
  "expectedRevision": 1,
  "audience": "gmOnly",
  "concealmentReason": "secret",
  "gmPresentation": "ghosted",
  "playerMechanics": { "collision": true, "sightBlocking": true, "lighting": false }
}
```

- `audience`: `gmOnly`, or `selectedMembers` with at least one id in `selectedMemberIds` (from `list_campaign_members`).
- `concealmentReason`: `trap`, `invisible`, `secret`, `reward` or `other`. A label for the DM.
- `gmPresentation`: `ghosted` draws it half-transparent for the DM; `normal` draws it as usual.
- `playerMechanics`: what the unseen entity still does to players who cannot see it. `collision` blocks their movement, `sightBlocking` blocks their line of sight, `lighting` lets its light reach them. Set all three `false` for an entity that should not exist for them.

In a batch, each transition carries `entityId`, `expectedRevision` and a full `visibility` object (`audience` may also be `everyone`, which takes no `concealmentReason`). Resending states that already hold is safe, so after any failure fix the cause and resend the whole batch.

Concealing or revealing one end of a linked portal applies the same audience to the other end. Players receive a loot container only when they can see the entity it sits on, so concealing that entity hides the container too. Concealing does not change the traps, notes or interactions linked to the entity.

## Failures

| Message | Cause and fix |
| --- | --- |
| "Spatial GM note changed. Refresh and reveal the stored block again." | `noteRevision` is stale. Reload, re-confirm the text, reveal with a new `revealId`. |
| "Reveal recipients must be current campaign players." | A member id is a DM or has left. Reload `list_campaign_members`. |
| "Spatial reveal ID was already used for different content or recipients." | Choose a new `revealId`. |
| "Present this location's attached Collection handout instead." | The note uses `campaignHandoutId`. The DM presents it in the app. |
| "Scene entity changed. Refresh and retry." | Stale visibility revision. `get_scene` again. |
| "Selected members requires at least one member ID." / "Member IDs apply only to Selected members." | Match `selectedMemberIds` to the `audience`. |
| "Linked portal endpoints must share one audience." | A batch gave two linked ends different visibility. Give both the same. |
