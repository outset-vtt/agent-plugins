---
name: add-outset-traps-loot-and-doors
description: Make an existing Outset scene interactive and keyed through MCP. Use for traps and hazards, loot containers and treasure, doors, locks and keys, secret doors, portals between scenes, levers and other object interactions, private GM notes and read-aloud, and hiding or revealing objects. Not for scene geometry, maps or props (build-outset-scenes) or encounters and sound (script-outset-encounters).
---

# Add traps, loot and doors to Outset scenes

Add the private, interactive layer to an existing scene: traps, loot containers, doors and portals, object interactions, keyed GM notes, and what each player can see.

## Before you start

- Tools: the families in the table below, plus `get_scene` and `list_campaign_scenes` to resolve ids and `get_authoring_payload_schema` for interaction and prepared-loot payloads.
- Scopes: `traps:read` and `traps:write`; `loot:read` and `loot:write`; `doors:read` and `doors:write`; `gm-notes:read` and `gm-notes:write`; `scenes:read` and `scenes:write` for portals, interactions and entity visibility; `actors:read` only if you look up character sheets with `list_campaign_actors`.
- The user must be a DM of the campaign (`role` is `dm` in `list_campaign_scenes`).
- If the Outset tools are missing, read the `use-outset` skill.

Never guess an id from a name. `list_campaign_scenes` returns campaign and scene ids. `get_scene` returns `entities` (`id`, `kind`, `name`, `position` `[x, y, z]`, `rotation`, `elevationLevel`, `visibility`), `maps` (uploaded 2D map entities) and `blockers` (walls). Positions and regions are absolute `world-v1` coordinates; a 2D point is `[x, z]`. When the user names a place that data cannot locate ("between rooms 2 and 3"), ask for the spot.

## Which tool for which job

| Job | Read first | Write | Reference |
| --- | --- | --- | --- |
| Trap or hazard | `discover_trap_rule_capabilities`, `list_traps` | `preview_trap_batch` then `apply_trap_batch` | [traps](references/traps.md) |
| Loot container on a prop or creature | `discover_inventory_capabilities`, `get_inventory_compendium_entry`, `list_loot_containers` | `preview_loot_container_batch` then `apply_loot_container_batch` | [loot](references/loot.md) |
| Door on an uploaded 2D map | `list_raster_doors` | `create_raster_door`, `update_raster_door`, `delete_raster_door` | [doors and portals](references/doors-and-portals.md) |
| Door, portcullis or trapdoor in modular terrain | `get_terrain_interaction` | `update_terrain_interaction` | [doors and portals](references/doors-and-portals.md) |
| Portal between scenes | `list_portal_endpoints` | `create_portal_endpoint`, `preview_portal_links` then `apply_portal_links` | [doors and portals](references/doors-and-portals.md) |
| Lever, chest lid, key requirement, linked objects | `list_entity_interactions`, `get_entity_interaction` | `preview_entity_interactions` then `save_entity_interactions` | [interactions](references/interactions.md) |
| Keyed room note, read-aloud, handout | `list_spatial_gm_notes` | `upsert_spatial_gm_note`, or `preview_spatial_gm_note_batch` then `apply_spatial_gm_note_batch` | [GM notes and visibility](references/gm-notes-and-visibility.md) |
| Hide or show a prop, terrain piece or portal | `get_scene` | `conceal_scene_entity`, `reveal_scene_entity`, `set_scene_entity_visibility_batch` | [GM notes and visibility](references/gm-notes-and-visibility.md) |

## What players can and cannot see

Authoring shows nothing to players. A new trap starts `hidden` and `armed`. New loot entries start `concealed`. A note is private. Saving an interaction runs nothing. A door or portal you create is visible to players unless you make it secret or hidden. Publishing the scene to the Marketplace packages this private layer for the buyer's DM (see `use-outset-marketplace`).

These tools change what players see or what happens at the table. Call them only when the DM asks for that outcome, and confirm the audience first:

| Tool | Effect at the table |
| --- | --- |
| `reveal_spatial_gm_note` | Copies the stored read-aloud or handout block to all players or to selected members. |
| `set_loot_visibility`, `search_loot_container` | Shows a container's contents to players who can reach it. |
| `transfer_loot` | Moves items into a character or the party inventory. |
| `change_trap_state`, `resolve_trap_check` | Shows a trap to the table, or arms or disables it. |
| `trigger_trap` | Springs the trap, posts to table chat and sends saving throw requests to players. |
| `operate_raster_door`, `update_terrain_interaction`, `set_entity_interaction_state` | Opens, locks or reveals a door or object. Opening can reveal loot bound to it. |
| `reveal_scene_entity`, `conceal_scene_entity`, `set_scene_entity_visibility_batch` | Changes which members see an entity. |

`revoke_spatial_gm_reveal` removes a live reveal, but a revealed handout stays in each recipient's journal until that player deletes it, and removing a note does not revoke its reveals. Treat a reveal as permanent.

Keep secret text in a note's `secrets`, `creatures`, `treasure` and `developments` fields. Players can be shown `readAloud` and `handout`, and they see an interaction's or loot container's `name` once they find the object.

## The shared write pattern

Traps, loot containers and note batches work the same way:

1. Read the current records and their revisions for the scene.
2. Read the capabilities tool for the family. Use only the check, save, damage, condition, currency and capability ids it returns.
3. Build the batch with ids you choose and reuse, so a later batch updates instead of duplicating. Omit `expectedRevision` to create; send the stored revision to update or remove.
4. Preview with a new UUID v4 as `operationId`. Show the user the `changes` list: what is created, updated and removed.
5. Apply with the same `operationId` plus the `baseRevision` and `previewHash` from the preview. Do not resend the payload.
6. Re-read with the family's list or get tool.

Portal links and interactions differ: the preview takes no batch `operationId`, and the apply or save call resends the identical payload with the `previewHash`. Doors, single notes and visibility changes are direct calls with no preview.

Repeating a call with the same operation id and the same input is a safe retry. Changed input needs a new id. A batch holds up to 250 operations (50 for interactions).

## Worked example: a trapped, locked treasure room

The scene has an uploaded map and a chest prop. Their entity ids come from `get_scene`.

1. `get_scene` for entity ids, then each family's list tool for what already exists.
2. `create_raster_door` on the map with `behavior: "normal"`, `locked: true` and an `accessRequirement` naming the key capability (see [doors and portals](references/doors-and-portals.md)).
3. `preview_entity_interactions` then `save_entity_interactions` to give the chest closed and open states, a lock, and `contents` reachable only while open (see [interactions](references/interactions.md)).
4. `preview_loot_container_batch` then `apply_loot_container_batch` for a container on the chest with `access` bound to that interaction, holding gold, a potion and a `progressionItem` key that grants the door capability (see [loot](references/loot.md)).
5. `preview_trap_batch` then `apply_trap_batch` for a dart trap in front of the chest (see [traps](references/traps.md)).
6. `upsert_spatial_gm_note` for room key `7` with read-aloud, secrets, and `links` to the chest and the trap id (see [GM notes and visibility](references/gm-notes-and-visibility.md)).
7. Re-read every family. Report that nothing was revealed.

## Recover from the usual failures

| Failure | Do this |
| --- | --- |
| Revision conflict ("changed", "stale") | Reload the record, redo the change, preview again with a new operation id. |
| "preview is stale" | Another write landed. Preview again and re-confirm if the diff changed. |
| "Use this object's interaction menu to change its state." | The door has a saved interaction. Use `set_entity_interaction_state` instead of the door tool. |
| Portal link refused for audience | Both ends need the same audience. Align them with `set_scene_entity_visibility_batch`, then preview again. |
| Transfer or portal operation `pending` | Poll `get_loot_transfer_operation` or `get_portal_operation` until `completed` or `failed`. |

## Finish

**Verify.** Re-read every family you changed (`list_traps`, `list_loot_containers`, `list_raster_doors`, `list_portal_endpoints`, `list_entity_interactions`, `list_spatial_gm_notes`) and confirm ids and states match what the user approved.

**Report.**

- what was created, updated and removed, by name and id;
- the state of each trap (`hidden` or `revealed`, `armed` or `disabled`), door (open or closed, locked, concealed) and container;
- what was revealed and to whom, if anything;
- what the DM does by hand at the table, such as applying trap damage.
