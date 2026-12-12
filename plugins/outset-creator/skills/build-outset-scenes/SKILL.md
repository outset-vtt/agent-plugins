---
name: build-outset-scenes
description: Sketch and compare 2D map layouts, revise a selected map, or build one playable Outset scene. Use for map upload, grid calibration, modular dungeon reconstruction, props, lighting, previews and live scene building. Not for creature concept art, persistent sheets or multi-scene adventure packages.
---

# Build Outset scenes

Stop at a requested sketch, preview or review. For a requested free, non-destructive scene build or edit, check the preview and apply without another chat confirmation. Respect client permissions and live tool requirements.

For live walkthroughs, build the entrance and rally point first. After each completed build, re-read the same scene and add the next room at its latest revision. Preserve intervening edits.

For artwork, start with [design and revise a map](references/map-artwork.md). Begin campaign work when the GM requests it.

## Before you start

- Tools: `get_authoring_payload_schema` and those in the table below.
- Scopes: `scenes:read` for reads and inspection, `scenes:write` for previews, applies and settings. Generated inputs also need `assets:generate`, and a generated monster with a pinned stat block needs `monsters:read`. Map upload needs `assets:write` and `assets:read`.
- The user must be a DM of the campaign (`role` is `dm` in `list_campaign_scenes`).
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
| Preview, check, apply | `preview_scene_build`, `get_scene_build_preview_artifact`, `approve_and_apply_scene_build_preview` |
| Follow and repair a build | `get_scene_build_summary`, `get_scene_build`, `refresh_scene_build_preview`, `retry_scene_build_items`, `revert_scene_build` |
| Render or measure a scene or pending build | `inspect_scene` |
| Check a creature can walk a route | `inspect_scene_navigation` |
| Upload a battle map image and add it to the campaign | `begin_map_upload`, `complete_map_upload`, `finalize_map_import`, `add_asset_to_campaign`, `get_asset_installation` |

## Facts to hold

- All positions are absolute world coordinates: `+X` right, `+Y` up, `+Z` down the map. Saved creature entities (`character`, `npc`, `monster`) carry the `world-v2` coordinate space with `position` at the feet; blueprints and everything else use `world-v1`.
- A new scene starts with a square grid, `gridOrigin` `[0,0]`, `gridLineSpacing` 1 and 5 feet per square, on a flat ground plane at height 0. Grid point `[c,r]` is world `gridOrigin + [c,r] * gridLineSpacing`.
- Never write a creature's Y. In a blueprint a creature takes `horizontalPosition` `[x,z]` and optional `altitude` above the ground there; `worldPosition` is for everything else. Creatures stand on every prop and terrain piece with a collider, so a token placed over a table stands on it. Leave altitude at 0 unless it flies.
- An existing-scene blueprint merges. Omitted content stays. Only `entities.remove`, `blockers.remove` and `encounter.removeEntryIds` delete.
Set fixed scenery and movable exceptions using [locks on the map](references/blueprint-patterns.md#locks-on-the-map).
- An `encounter` section saves an encounter preset and a draft. Nothing starts until the DM says so (see `script-outset-encounters`).
- `update_scene_settings` and `update_campaign_scene_layout` apply at once, with no preview. A settings change advances the scene revision, so refresh any pending preview afterward.

## Workflow

1. **Read.** Call `list_campaign_scenes` for the exact `campaignId` and `sceneId`. For an existing scene call `get_scene` and keep its `revision`, entity ids, `maps` and `environment`.
2. **Find inputs.** Page `list_scene_build_inputs` with `kind`, `query` or `modularOnly`. Each item's `id` is the `collectionItemId` to place. Generate only what no ready item covers, and only if the user allows paid work; otherwise report what is missing. With no map and no terrain kit, props stand on the bare ground plane: tell the user the room has no floor or wall art.
3. **Load the schema.** Call `get_authoring_payload_schema` with the `sceneBlueprint` contract. The server validates `blueprint` strictly against it.
4. **Draft.** Write the blueprint with stable keys, following [blueprint patterns](references/blueprint-patterns.md). For rooms and corridors from a terrain kit, start from `draft_modular_dungeon_blueprint` and add props, lights and creatures to the returned blueprint. Every `entities.create` entry needs an explicit `patch.visibility`.
5. **Preview.** Call `preview_scene_build` with a fresh UUID v4 `submissionId`. It stores a build in status `preview` and changes nothing. Keep `id`, `previewHash`, `baseRevision`, `diff`, `warnings` and `estimate`.
6. **Inspect.** Call `inspect_scene` on the build to see the assembled result before apply.
7. **Check.** Call `get_scene_build_preview_artifact`. Match the target, diff, warnings, dependencies and credit ceiling to the request. Stop while `stale` is true or `approvable` is false. For paid or destructive changes, show the [approval packet](references/approval-and-recovery.md#approval-packet) and obtain approval of that exact artifact.
8. **Apply.** Call `approve_and_apply_scene_build_preview` with the verified `buildId` and `artifactId` for the authorized changes. A changed blueprint needs a fresh preview.
9. **Follow.** Poll `get_scene_build_summary` until the status is `completed`, `completed_with_errors`, `conflict`, `failed` or `reverted`.
10. **Verify.** Re-read `get_scene`, then `inspect_scene` at the new revision.

### Worked example: a new lit chamber

1. `list_campaign_scenes` returns the campaign with `role` `dm`.
2. `list_scene_build_inputs` `{ "campaignId": "<campaignId>", "modularOnly": true, "limit": 100 }` returns the kit's floors, walls, corners and a door.
3. `draft_modular_dungeon_blueprint` with rooms and one door (full call in [modular dungeons](references/modular-dungeons.md#draft-call)) returns a blueprint.
4. Add a brazier prop with a `light` and a generated altar to that blueprint (see [blueprint patterns](references/blueprint-patterns.md#new-scene)).
5. `preview_scene_build` `{ "submissionId": "7f0c2a52-0d4e-4b53-9d0c-2f6f0a1e9b11", "blueprint": { ... } }` returns `id` "<buildId>" and status `preview`.
6. `inspect_scene` `{ "request": { "target": { "kind": "build", "buildId": "<buildId>", "expectedPreviewHash": "<previewHash>" }, "views": ["overview", "top"] } }`.
7. `get_scene_build_preview_artifact` `{ "buildId": "<buildId>" }` returns the PNG and `artifactId`. Show the approval packet for the paid altar and obtain approval. A free build using a ready altar can proceed directly.
8. `approve_and_apply_scene_build_preview` `{ "buildId": "<buildId>", "artifactId": "<artifactId>" }`.
9. `get_scene_build_summary` `{ "buildId": "<buildId>" }` until terminal, then `get_scene` and `inspect_scene`.

## References

- [Coordinates and maps](references/coordinates-and-maps.md): read before any position or grid calibration. It covers upload through calibration.
- [Blueprint patterns](references/blueprint-patterns.md): read when writing a blueprint.
- [Modular dungeons](references/modular-dungeons.md): read when building rooms from a terrain kit, replacing a terrain region, or rebuilding a 2D map in 3D.
- [Composition and placement](references/composition-and-placement.md): read when dressing a scene, fitting props, placing lights or reviewing renders.
- [Approval and recovery](references/approval-and-recovery.md): read before asking for approval and whenever a build is stale, partial, failed or needs a revert.

## What belongs to other skills

- Named NPCs and player characters: `manage-outset-characters`. A blueprint cannot create or move them.
- Monster sheets and token links: `manage-outset-monsters`. A blueprint places a monster only from a ready `monster` item in the Collection. When there is none, apply the build, then place stat-block tokens with `place_compendium_monsters` from that skill. Running the encounter is `script-outset-encounters`.
- Door behavior, traps, loot, portals, interactions and private GM notes: `add-outset-traps-loot-and-doors`.
- Reusable assets: `generate-outset-assets`. Terrain kits: `create-outset-terrain-kits`.
- Several linked scenes prepared from one adventure: `prepare-outset-adventures`.

## Finish

**Verify.** Re-read `get_scene` and confirm what the diff promised. Run `inspect_scene` on the saved revision from `overview` and `top`, plus one `low` view of the main landmark; `complete` false means visuals are missing, so the image is not full evidence. When the scene holds a creature, check one route from the entrance with `inspect_scene_navigation`.

**Report.** The build status, scene id and build id, final revision, credits from the returned estimate, failed asset keys, unresolved warnings, anything the request asked for that you could not place, and which fixed and movable props you verified. Never report success from a preview or a build still `queued`, `generating` or `applying`.
