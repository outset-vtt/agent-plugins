# Tokens and control

How a character or NPC sheet gets a token, how the token moves, and who controls it.

## Contents

- [One sheet, one token](#one-sheet-one-token)
- [Which token tool](#which-token-tool)
- [Position fields](#position-fields)
- [Place or send to another scene](#place-or-send-to-another-scene)
- [Relocate a placed token](#relocate-a-placed-token)
- [Link and unlink an existing token](#link-and-unlink-an-existing-token)
- [Operations](#operations)
- [Owners and controllers](#owners-and-controllers)
- [Failures and what to do](#failures-and-what-to-do)

## One sheet, one token

A persistent character or NPC sheet has at most one token in the campaign. The sheet records it as `sheet.token.placement` with a `sceneId` and an `entityId`. No `placement` means the sheet is unplaced. Every token tool changes the sheet, so `actorRevision` changes after each completed operation. Call `get_actor` before the next write that needs a revision.

## Which token tool

| Job | Tool | Needs a revision |
| --- | --- | --- |
| First token for an unplaced sheet | `place_actor_token` with a new `entityId` | No |
| Send a placed sheet to another scene | `place_actor_token` with the new `sceneId` and a new `entityId` | No |
| Move a placed token to a coordinate in its scene | `relocate_actor_token` | `expectedActorRevision` |
| Attach a sheet to a token that already stands in a scene | `link_actor_to_token` | `expectedActorRevision` |
| Detach a sheet from its token, leaving the token | `unlink_actor_from_token` | `expectedActorRevision` |
| Check any of the above | `get_actor_operation` | No |

## Position fields

- `horizontalPosition`: world `[x, z]` of the token's footprint origin, not the center of the model. Use absolute world coordinates from the scene. To turn a map pixel or a grid reference into world coordinates, use `project_scene_coordinate`; the `build-outset-scenes` skill explains scene coordinates.
- `altitude`: height above the ground or prop beneath the creature, 0 or more. A new token defaults to 0. Omit it on an existing token to keep its height. Send `0` to put a flying token back on the ground.
- `elevationLevel`: integer floor level for scenes with more than one level.
- `rotation`: three numbers.
- `tokenOverrides`: per-placement appearance with the same keys as `tokenDefaults` except `rotation`. Use `visible` or `visibility` here to place a token that players should not see yet.

## Place or send to another scene

`place_actor_token` needs `campaignId`, `actorId`, `sceneId`, `entityId` and `operationId`.

- For a new token, `entityId` is an id you choose. It must not belong to any other entity in that scene, or the operation fails with "Target entity <id> already exists."
- Omit `horizontalPosition` on a new token to put it at the scene's rally point, snapped to the grid.
- When the sheet already has a token in another scene, the old token is removed after the new one is placed. Hit points, inventory and owners travel with the sheet.
- The scene must be active. An archived scene fails.

Use `relocate_actor_token` instead when you are moving a token the players can already see, so that a sheet edited by someone else since your read stops the move.

## Relocate a placed token

`relocate_actor_token` needs everything `place_actor_token` needs plus `horizontalPosition` and `expectedActorRevision`. Use the `sceneId` and `entityId` from `sheet.token.placement`.

```json
{
  "campaignId": "<campaignId>",
  "actorId": "npc-branna-fen",
  "sceneId": "<sceneId>",
  "entityId": "token-branna-fen",
  "operationId": "c2d9a1f4-6b3e-4f7a-8d15-0e9b7a4c3d21",
  "horizontalPosition": [18, -2],
  "expectedActorRevision": "9f2c4e6a8b0d1f3a5c7e9b1d3f5a7c9e0b2d4f6a8c0e1a3b5d7f9c1e3a5b7d9f"
}
```

The token lands on the requested coordinate when it is open. When it is blocked, it lands on the nearest open space within 6 grid spaces. With no open space the operation fails and the token stays where it was. A token with Free move turned on always lands on the requested coordinate. A sheet with no token fails with "Actor does not have a token to relocate."

## Link and unlink an existing token

Use `link_actor_to_token` when a scene build or the DM already put a token on the map and it should use this sheet.

- Find the token with `get_scene` (scope `scenes:read`) and use its entity id.
- The token's kind must equal the sheet's `kind`: a `character` token for a character sheet, an `npc` token for an NPC sheet. A monster token cannot take a character or NPC sheet. For a monster token, either use the monster tools or place a new token for the sheet with `place_actor_token`.
- The token must be unlinked or already linked to this sheet. A sheet that already has a token elsewhere cannot be linked to a second one.
- Linking copies the token's appearance onto the sheet and clears any controllers that were set on the token. Control then follows the sheet's owners.

`unlink_actor_from_token` takes the same input. It clears the link and the sheet's `placement`. The token stays in the scene with no sheet and no owners; the sheet keeps its data and can be placed or linked again.

## Operations

Place, relocate, link and unlink each return an operation with `operationId`, `kind` (`place`, `relocate`, `link`, `unlink`), `status`, and `error` when it failed.

- `status` is `pending`, `completed` or `failed`. Only `completed` and `failed` are final.
- Poll `get_actor_operation` with `campaignId` and the same `operationId`.
- `operationId` must be a UUID v4. Repeating the id with identical input returns the same operation and is the right way to retry a lost response. The same id with different input fails with "Actor operation ID was used with different input."
- After a `failed` operation, fix the cause and submit again with a new `operationId`.

## Owners and controllers

Outset has two ways to let a campaign member move and act with a token.

| | Owners | Controllers |
| --- | --- | --- |
| Belongs to | The sheet, in every scene | One token in one scene |
| Applies to | Tokens linked to a sheet | Creature tokens with no sheet link |
| Set with | `set_actor_owners` | `set_scene_entity_controllers` |
| Shown by `get_control_assignments` as | `source: "actorOwners"` | `source: "manual"` |

- `set_actor_owners` takes `expectedRevision` and `ownerMemberIds`, which replaces the list. Every id must be a `memberId` from `get_actor_authoring_context`. An empty list leaves the token to the DMs. Owners also see notes and rows whose `visibility` is `owners`, so check a sheet's notes before giving a player ownership of an NPC.
- `set_scene_entity_controllers` takes `sceneId`, `entityId` and `controllerMemberIds`, which replaces the list for that token. It has no revision. On a linked token it fails with "Linked token control comes exclusively from actor owners."
- A monster token placed with a stat block is linked to its own monster sheet, so it is owner controlled too. Change those owners through the `manage-outset-monsters` skill.
- DMs can always control every token.

To hand a player their character: set the player's `memberId` as the only owner with `set_actor_owners`, then confirm with `get_control_assignments` for the scene that the token's `memberIds` shows that member.

## Failures and what to do

| Message | Cause | Fix |
| --- | --- | --- |
| "Actor revision is stale." | The sheet changed after your read. | `get_actor`, then resend with the new `actorRevision`. |
| "Token kind must match the character or NPC actor." | The token is missing, or its kind differs from the sheet's. | Pick a token of the right kind or place a new one. |
| "Token is already linked to another actor." | Another sheet holds the token. | Unlink that sheet first if the user wants the swap. |
| "Persistent character and NPC actors can have only one token." | The sheet is placed elsewhere. | Unlink the old token, or use `place_actor_token` to move the sheet. |
| "Linked actor token not found." | Unlink named a token that is not linked to this sheet. | Read `sheet.token.placement` and use those ids. |
| "No open space within 6 grid spaces of the destination" | Arrival was blocked. | Choose another coordinate or clear the area. |
| "Actor owner <id> is not a campaign member." | An owner or controller id is not in `members`. | Reload `get_actor_authoring_context` and use a listed `memberId`. |
| "Unlink or remove the actor token before deleting the actor." | `delete_actor` on a placed sheet. | Unlink, poll to `completed`, re-read, then delete. |
