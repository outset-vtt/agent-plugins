# Doors and portals

## Contents

- Two kinds of door
- Raster doors
- Modular terrain doors
- Locks and keys
- Portals
- Failures

## Two kinds of door

| Scene is built from | Door kind | Tools |
| --- | --- | --- |
| An uploaded 2D map image with wall blockers | Raster door | `list_raster_doors`, `get_raster_door`, `create_raster_door`, `update_raster_door`, `operate_raster_door`, `delete_raster_door` |
| Modular 3D terrain pieces | Door, portcullis or trapdoor built into a terrain entity | `get_terrain_interaction`, `update_terrain_interaction` |

Both kinds are also interaction hosts. Once a door has a saved interaction definition (see [interactions](interactions.md)), `operate_raster_door` and `update_terrain_interaction` refuse it with "Use this object's interaction menu to change its state." From then on, change its state with `set_entity_interaction_state`. Check the `configured` flag in `list_entity_interactions` to know which path applies.

## Raster doors

A raster door replaces a stretch of an existing wall. Closed, it blocks movement and sight like the wall did. Open, it lets both through.

### Create

1. `get_scene`. Take the map entity id from `maps[].entityId` and find the wall in `blockers` that the door sits on. Each blocker has an `id` and `worldStart` and `worldEnd` as `[x, z]` points. If the user describes the doorway by room names, ask which wall or coordinates they mean.
2. Choose `worldStart` and `worldEnd` on that wall: the two ends of the doorway, as `[x, z]`.
3. Call `create_raster_door`:

```json
{
  "campaignId": "<campaignId>",
  "sceneId": "<crypt sceneId>",
  "operationId": "7e2b9c40-5a1f-4d83-b6e7-2c9f0a1d3e55",
  "sourceMapEntityId": "<map entityId>",
  "worldStart": [20, -5],
  "worldEnd": [20, 0],
  "elevationLevel": 0,
  "behavior": "normal",
  "locked": true,
  "accessRequirement": { "capabilityId": "accessKey:crypt-door", "sources": ["character", "party"] }
}
```

The result is `door` with a server-assigned `id`, a string `revision`, `discoveryState`, `physicalState` and `locked`. Every new door starts closed. `locked: true` alone makes a door only the DM can unlock; add `accessRequirement` when a key should open it.

- `behavior: "normal"` creates a door players can see.
- `behavior: "secret"` creates a door with `discoveryState: "concealed"`. Players see an unbroken wall until it is revealed.
- `sourceBlockerId` names the wall when the doorway could match more than one.
- `elevationLevel` must match the wall's level.

Geometry cannot be changed. To move a door, delete it and create it again.

### Change

`update_raster_door` changes `behavior` or `accessRequirement` (send `null` to remove the key requirement). It needs `expectedRevision` from `get_raster_door`.

`operate_raster_door` takes `action`: `open`, `close`, `lock`, `unlock`, `reveal` or `conceal`. Only a secret door can be concealed. Opening, unlocking and revealing change what players see and where they can walk, so call them only when the DM asks.

```json
{
  "campaignId": "<campaignId>",
  "sceneId": "<crypt sceneId>",
  "doorId": "<id from create_raster_door>",
  "operationId": "a4d1f6b8-0c27-4e59-9b3a-8e1c5d7f2a90",
  "expectedRevision": "<revision from get_raster_door>",
  "action": "reveal"
}
```

`delete_raster_door` restores the original wall. It fails if the wall around the door was edited after the door was made; restore the wall first.

## Modular terrain doors

Terrain doors come with the terrain pieces placed by `build-outset-scenes`. Find them with `list_entity_interactions`: entries whose target has `kind: "modularTerrain"` carry the `entityId` and `interactionId` you need.

1. `get_terrain_interaction` with `campaignId`, `sceneId`, `entityId`, `interactionId`. Keep the 64-character `revision`.
2. `update_terrain_interaction` with that `expectedRevision` and a `patch`:

```json
{
  "campaignId": "<campaignId>",
  "sceneId": "<sceneId>",
  "entityId": "<gatehouse entityId>",
  "interactionId": "portcullis",
  "expectedRevision": "<revision from get_terrain_interaction>",
  "patch": {
    "openState": "closed",
    "locked": true,
    "accessRequirement": { "capabilityId": "accessKey:gatehouse", "sources": ["party"] }
  }
}
```

`patch` fields: `openState` (`open` or `closed`), `locked`, `revealed`, `accessRequirement` (or `null` to clear). Send at least one. An interaction can be opened only when it is unlocked and revealed. This tool has no operation id; sending a state that already holds is a no-op.

## Locks and keys

`accessRequirement` names a `capabilityId` and where to look for it: `sources` is `character`, `party`, or both. A player whose character (or the party inventory) holds an item with that capability can unlock the door. Create the key as a `progressionItem` in a loot container with the same capability id and `use: "retained"` (see [loot](loot.md)). The match is on the id string, never on the item name.

For anything richer (a lever that opens a far gate, a door that needs a check, a key that is used up), author an interaction definition instead. See [interactions](interactions.md).

## Portals

A portal endpoint is an entity in a scene. Two linked endpoints, in the same or different scenes of one campaign, let a creature standing on one arrive at the other. Linking is always reciprocal.

### Create endpoints

Call `list_portal_endpoints` for each scene first; stairs or a gate may already have an endpoint. Otherwise call `create_portal_endpoint` once per end. You choose `entityId`. Put `worldPosition` where creatures should stand to travel and arrive, for example on the stairs prop's `position` from `get_scene`.

```json
{
  "campaignId": "<campaignId>",
  "sceneId": "<crypt sceneId>",
  "entityId": "portal-crypt-stairs-up",
  "name": "Stairs to the chapel",
  "worldPosition": [32, 0, -10],
  "direction": "both"
}
```

- `worldPosition` is `[x, y, z]`. Optional `rotation`, `size` and `elevationLevel`.
- `direction`: `both`, `outbound` (leave only) or `inbound` (arrive only).
- `enabled: false` creates a portal nobody can use yet.
- `visibility` is optional. Omit it for a portal everyone sees. For a hidden portal, send the full object: `audience` (`gmOnly`, `everyone` or `selectedMembers`), `selectedMemberIds` (`[]` unless selected), `gmPresentation` (`ghosted` or `normal`) and `playerMechanics` (`collision`, `sightBlocking`, `lighting`).

Creating an endpoint links nothing. Calling again with the same `entityId` and identical content is a safe retry; different content under the same id is refused.

### Link

1. `list_portal_endpoints` for each scene (`unlinkedOnly: true` narrows the list). Each endpoint reports `linked`, `visible`, `enabled`, `direction`, a 64-character `revision` and its `destination`.
2. `preview_portal_links` with one entry per pair. Each pair has its own UUID v4 `operationId`:

```json
{
  "campaignId": "<campaignId>",
  "links": [
    {
      "operationId": "d2c8e1a6-9f43-4b70-a15d-6e0b3c7f8d21",
      "source": { "sceneId": "<crypt sceneId>", "entityId": "portal-crypt-stairs-up" },
      "target": { "sceneId": "<chapel sceneId>", "entityId": "portal-chapel-stairs-down" }
    }
  ]
}
```

3. Show the user the pairs. Then `apply_portal_links` with the identical `links` array plus `baseRevision` and `previewHash` from the preview.
4. Each entry in `results` has `status` `pending`, `completed` or `failed`. Poll `get_portal_operation` with each link's `operationId` until `completed` or `failed`.
5. `list_portal_endpoints` again and confirm each `destination`.

Rules the preview enforces:

- Both ends have the same player audience. Align them first with `set_scene_entity_visibility_batch` (see [GM notes and visibility](gm-notes-and-visibility.md)).
- The two `direction` values allow travel at least one way.
- An endpoint appears once per batch and cannot link to itself.
- Neither scene is archived.

Once linked, changing the audience of one end through the visibility tools applies the same audience to the other end.

### Change or unlink

- `update_portal_endpoint`: `patch` with `enabled` and/or `direction`, a UUID v4 `operationId`, and `expectedRevision` from `list_portal_endpoints`. Disabling a portal stops players from using it.
- `unlink_portal_endpoint`: `endpoint` (`sceneId`, `entityId`) and a UUID v4 `operationId`. It removes the link from both ends and keeps both entities. Poll `get_portal_operation` while `status` is `pending`.

## Failures

| Message | Cause and fix |
| --- | --- |
| "Draw the door along one existing wall blocker." | `worldStart` and `worldEnd` are not on a wall of that map at that elevation. Re-read `blockers`. |
| "More than one wall matches this doorway." | Pass `sourceBlockerId` or tighten the two points. |
| "Door settings changed. Refresh and try again." / "Door state changed." | Stale revision. `get_raster_door`, then retry with a new operation id. |
| "Only secret doors can be concealed." | Set `behavior: "secret"` with `update_raster_door` first. |
| "Door access requires a retained inventory capability." | An item already carries that capability as `consumed` or `charged`. Use a `retained` key, or author an interaction for a consumable key. |
| "Opening an interaction requires it to be unlocked and revealed." | Patch `locked: false` and `revealed: true` with the open. |
| "Linked portal endpoints must have the same player audience." | Align both audiences, then preview again. |
| "Portal link preview is stale. Preview it again." | An endpoint changed. Preview again and re-confirm. |
| "Portal endpoint ... is already linked." | Unlink it with `unlink_portal_endpoint` first, after the user agrees to drop the old destination. |
| "Portal endpoint revision is stale. List endpoints again." | Reload with `list_portal_endpoints`. |
