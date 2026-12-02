---
name: build-outset-scenes
description: Build or revise one Outset scene through MCP. Use for a new scene, map upload, grid calibration, modular dungeon terrain, props, lighting, scene settings, and build preview, apply, retry or revert. Not for monster sheets (manage-outset-monsters), NPCs (manage-outset-characters), traps, loot or doors (add-outset-traps-loot-and-doors), or multi-scene adventures (prepare-outset-adventures).
---

# Build Outset scenes

Build one playable scene at a time: its map or modular terrain, props, lights, environment, grid and settings. Every content change goes through a scene build: you write a `SceneBuildBlueprintV2`, the server previews it, the user approves a rendered artifact, and the server applies it.

## Before you start

- Tools: `get_authoring_payload_schema` and those in the table below.
- Scopes: `scenes:read` for reads and inspection, `scenes:write` for previews, applies and settings. Generated inputs also need `assets:generate`, and a generated monster with a pinned stat block needs `monsters:read`. Map upload needs `assets:write`.
- You must be a DM of the campaign (`role: "dm"` in `list_campaign_scenes`).
- If the Outset tools are missing, read the `use-outset` skill.

## Which tool for which job

| Job | Tool |
| --- | --- |
| Find campaigns, scenes, groups, `layoutRevision` | `list_campaign_scenes` |
| Read entities, maps, environment, blockers, `revision` | `get_scene` |
| Name, camera, grid visibility, travel map, arrival audio, fixed time and weather | `update_scene_settings` |
| Scene order and groups | `update_campaign_scene_layout` |
| Pixel, map UV, world and grid conversion | `project_scene_coordinate` |
| Find ready Collection items to place | `list_scene_build_inputs` |
| Compile rooms into modular terrain | `draft_modular_dungeon_blueprint`, `get_terrain_region` |
| Preview, show, apply | `preview_scene_build`, `get_scene_build_preview_artifact`, `approve_and_apply_scene_build_preview` |
| Follow and repair a build | `get_scene_build_summary`, `get_scene_build`, `refresh_scene_build_preview`, `retry_scene_build_items`, `revert_scene_build` |
| Render or measure a scene or pending build | `inspect_scene` |
| Check a creature can walk a route | `inspect_scene_navigation` |
| Upload a battle map image | `begin_map_upload`, `complete_map_upload`, `finalize_map_import`, `resolve_prepared_map` |

## Facts to hold

- Resolve campaign, scene, entity and Collection ids from list or get tools. Never guess an id from a name.
- All positions are absolute world coordinates: `+X` right, `+Y` up, `+Z` down the map. Blueprints, blockers, the environment and every non-creature entity use `world-v1`. Saved creature entities (`character`, `npc`, `monster`) carry `coordinateSpace: "world-v2"`, with `position` at the feet.
- Never write a creature's Y. In a blueprint a creature takes `horizontalPosition: [x,z]` and optional `altitude` above the ground there; `worldPosition` is rejected for creatures. Creatures stand on the scene's collision world (every prop and terrain piece with a collider), so a token placed over a table stands on the table. Leave altitude at 0 unless it flies.
- An existing-scene blueprint merges. Omitted content stays. Only `entities.remove`, `blockers.remove` and `encounter.removeEntryIds` delete.
- A build locks every terrain entity and modular piece it creates on the map (`canvasLocked: true`). Props are created unlocked and no MCP field locks them. Default: fixed scenery locked, anything handled in play unlocked. See [blueprint patterns](references/blueprint-patterns.md#locks-on-the-map).
- `update_scene_settings` and `update_campaign_scene_layout` apply at once, with no preview. A settings change advances the scene revision, so refresh any pending build preview afterward.

## Workflow

1. **Read.** Call `list_campaign_scenes`. For an existing scene call `get_scene` and keep its `revision`, entity ids, `maps` and `environment`.
2. **Find inputs.** Page `list_scene_build_inputs` with `kind`, `query` or `modularOnly`. Generate only what no ready item covers.
3. **Load the schema.** Call `get_authoring_payload_schema` with `contract: "sceneBlueprint"`. The server validates `blueprint` strictly against it.
4. **Draft.** Write the blueprint with stable keys. For rooms and corridors from a terrain kit, start from `draft_modular_dungeon_blueprint` and add props, lights and creatures to the returned blueprint. Every `entities.create` entry needs an explicit `patch.visibility`.
5. **Preview.** Call `preview_scene_build` with a fresh UUID `submissionId`. It stores a build in status `preview` and changes nothing in the scene. Keep `id`, `previewHash`, `baseRevision`, `diff`, `warnings` and `estimate`.
6. **Inspect.** Call `inspect_scene` on the build to see the assembled 3D result before anyone pays for it.
7. **Show.** Call `get_scene_build_preview_artifact`. Show the user the PNG, every removal, every warning, each generation prompt, and `proposedMaxEstimatedCreditMicros`. Do not continue while `stale` is true or `approvable` is false.
8. **Apply.** After the user approves that artifact, call `approve_and_apply_scene_build_preview` with its `buildId` and `artifactId`. This is the paid and destructive step.
9. **Follow.** Poll `get_scene_build_summary` until the status is `completed`, `completed_with_errors`, `conflict`, `failed` or `reverted`.
10. **Verify.** Re-read `get_scene`, then `inspect_scene` at the new revision.

### Worked example: a new lit chamber

1. `list_campaign_scenes` returns `campaignId: "cmp_41c2"` with `role: "dm"`.
2. `list_scene_build_inputs` `{ "campaignId": "cmp_41c2", "modularOnly": true, "limit": 100 }` returns the installed kit's floors, walls, corners and a door.
3. `draft_modular_dungeon_blueprint` with rooms and one door (full call in [modular dungeons](references/modular-dungeons.md#draft-call)) returns a blueprint.
4. Add a brazier prop with a `light` and a generated altar to that blueprint (see [blueprint patterns](references/blueprint-patterns.md#new-scene)).
5. `preview_scene_build` `{ "submissionId": "7f0c2a52-0d4e-4b53-9d0c-2f6f0a1e9b11", "blueprint": { ... } }` returns `id: "bld_9a1"` with `status: "preview"`.
6. `inspect_scene` `{ "request": { "target": { "kind": "build", "buildId": "bld_9a1", "expectedPreviewHash": "<previewHash>" }, "views": ["overview", "top"] } }`.
7. `get_scene_build_preview_artifact` `{ "buildId": "bld_9a1" }` returns the PNG and `artifactId`. Show it and get approval.
8. `approve_and_apply_scene_build_preview` `{ "buildId": "bld_9a1", "artifactId": "<artifactId>" }`.
9. `get_scene_build_summary` `{ "buildId": "bld_9a1" }` until terminal, then `get_scene` and `inspect_scene` on the saved revision.

## References

- [Coordinates and maps](references/coordinates-and-maps.md): read before any position, map upload, grid calibration or multi-level work.
- [Blueprint patterns](references/blueprint-patterns.md): read when writing a blueprint; worked `SceneBuildBlueprintV2` examples, limits, lights, locks.
- [Modular dungeons](references/modular-dungeons.md): read when building rooms from a terrain kit, replacing a terrain region, or rebuilding a 2D map in 3D.
- [Composition and placement](references/composition-and-placement.md): read when dressing a scene, fitting props, placing lights or reviewing renders.
- [Approval and recovery](references/approval-and-recovery.md): read before asking for approval and whenever a build is stale, partial, failed or needs a revert.

## What belongs to other skills

- Named NPCs and player characters need persistent sheets, which a blueprint cannot create or move. Use `manage-outset-characters`.
- Monster sheets and token links: `manage-outset-monsters`. A blueprint can place a ready monster item; scripting the fight is `script-outset-encounters`.
- Door behavior, traps, loot, portals, interactions and private GM notes: `add-outset-traps-loot-and-doors`. Scenes have no notes field.
- Reusable assets: `generate-outset-assets`. New terrain kits: `create-outset-terrain-kits`.
- Several linked scenes, or placing a newly uploaded personal map: `prepare-outset-adventures`.

## Finish

Re-read `get_scene` and confirm what the diff promised. Run `inspect_scene` on the saved revision from `overview` and `top`, plus one `low` view of the main landmark; `complete: false` means visuals are missing, so the image is not full evidence. When the scene holds a creature, check one route from the entrance with `inspect_scene_navigation`.

Report: the build status, scene id and build id, final revision, credits from the returned estimate, failed asset keys, unresolved warnings, and which props the DM should lock or leave unlocked. Never report success from a preview or a build that is still `queued`, `generating` or `applying`.
