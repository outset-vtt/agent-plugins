# Coordinates and maps

Read this before any position, map upload, grid calibration, map-linked content or multi-level work.

## Contents

1. [Coordinate rules](#coordinate-rules)
2. [Creatures and the ground](#creatures-and-the-ground)
3. [Projection](#projection)
4. [Map upload](#map-upload)
5. [Grid calibration](#grid-calibration)
6. [Map-linked content](#map-linked-content)
7. [Movement checks](#movement-checks)

## Coordinate rules

- Scene `[0,0,0]` is the world origin. `+X` is right, `+Y` is up, `+Z` is down the map as seen from above.
- Two coordinate spaces exist and both are absolute world coordinates. Blueprints, blockers, the environment and every non-creature entity declare `world-v1`. Saved creature entities (`character`, `npc`, `monster`) declare `world-v2`, and their `position` is `[x,y,z]` at the feet. Read the space on each entity; do not rewrite it.
- Entity transforms are `[x,y,z]`. Horizontal points and segments, such as blocker endpoints and `gridOrigin`, are `[x,z]`.
- A map entity's position is its world center. Image pixels and `mapUv` start at the image's top-left corner, so pixel `[0,0]` is not world `[0,0]`. `get_scene` returns each map's `worldCorners` and `worldBounds`.
- `gridOrigin` is a world `[x,z]` point and `gridLineSpacing` is a world distance. The grid is a measuring and snapping overlay. Changing it does not move or resize placed content.
- Physical distance is `worldDistance / gridLineSpacing * feetPerGridUnit`.
- `elevationStepWorld` is the world height of one floor. It is independent of grid spacing.
- Grid coordinates are for reasoning only. Convert them to world before you put them in a blueprint. The exception is `draft_modular_dungeon_blueprint`, which takes grid cells and returns world transforms.

## Creatures and the ground

Creatures stand on the scene's collision world: every prop and ordinary terrain piece with a collider, and every modular walkable surface. Nothing is flagged as walkable; a table is as solid as a floor. An empty scene has a ground plane at height zero.

- In a blueprint, place a monster with `horizontalPosition: [x,z]`. The server works out its Y from the ground there.
- `altitude` is world units above that ground, not above zero. A monster on a second-floor balcony has altitude 0. Never put the floor's height into `altitude`.
- `elevationLevel` selects which floor the creature belongs to. A build keeps the floor you name.
- When a spot has stacked surfaces, a new creature lands on the highest walkable surface of its floor, so a monster placed over a dais stands on the dais.
- On an update, omitting `altitude` keeps the creature's current height above the ground. Do not zero altitudes in bulk: an existing positive altitude can be a deliberate flyer.
- Moving or replacing terrain under a creature changes what it stands on. Re-inspect afterward.

To confirm grounding, run `inspect_scene` on the build or saved scene with a `low` view focused on the creature. Each creature in the result has `grounding` with `altitude`, `support` and `contactAnchorWorld`. `support.status: "unresolved"` means nothing lies beneath it on its floor or a collider is not ready; fix that before you call the creature grounded.

## Projection

Use `project_scene_coordinate` for every conversion between image pixels, `mapUv`, world and grid. Do not redo the arithmetic yourself; map rotation and scale are easy to get wrong. It needs a map entity that already exists in the scene.

```json
{ "campaignId": "cmp_41c2", "sceneId": "scn_chapel",
  "projection": { "kind": "pixelToWorld", "mapEntityId": "ent_map_1",
    "pixel": [1600, 900], "imageSize": { "width": 3200, "height": 1800 } } }
```

Other `projection` shapes:

```json
{ "kind": "mapUvToWorld", "mapEntityId": "ent_map_1", "mapUv": [0.25, 0.75] }
{ "kind": "worldToMapUv", "mapEntityId": "ent_map_1", "worldPoint": [-6.5, 3.25] }
{ "kind": "worldToGrid", "worldPoint": [-6.5, 3.25] }
```

`imageSize` is the image's natural pixel size, not a resized screenshot. A `worldToMapUv` result outside 0 to 1 is off the image. Never store a `worldToGrid` result as a world point.

## Map upload

Image bytes never travel inside a tool call.

1. Compute the file's exact byte length and lowercase hex SHA-256. Limit: 7,340,032 bytes; PNG, JPEG, WebP or GIF.
2. `begin_map_upload` with a fresh UUID `operationId`, `fileName`, `mimeType`, `byteLength`, `sha256`, and optionally `name`, `naturalWidth`, `naturalHeight`, `widthUnits`, `heightUnits`.
3. Send the raw bytes with the returned `method` (`PUT`) to `uploadUrl` with the returned `headers`, before `expiresAt`. The URL is a short-lived credential: do not print it or save it.
4. `complete_map_upload` with `uploadId`. It returns a `draftId`.
5. `finalize_map_import` with `draftId` and, when known, `name`, `widthUnits` and `heightUnits` (the map's placed width and depth in grid units, up to 200 each) and `grid` (`gridTopology`, `gridLineSpacing`, `originOffset`). Keep the image's aspect ratio in the two unit values.

```json
{ "operationId": "0b6f6d0e-1c52-4d0a-9a44-6b0a3f1f8c2e", "fileName": "chapel.png", "mimeType": "image/png",
  "byteLength": 2483911, "sha256": "9f2c1d0b7a6e5f4c3b2a19080706050403020100ffeeddccbbaa998877665544",
  "name": "Drowned Chapel", "naturalWidth": 3200, "naturalHeight": 1800 }
```

Repeating `begin_map_upload` with the same `operationId` and input is a safe retry. Finalizing twice returns the first result.

`detectWalls: true` asks an AI to find walls. It is the only paid part: it needs `assets:generate` and spends credits, so get the user's approval first. The default is `false`.

The result is a personal map in the user's account, not yet a campaign item. To place it:

- If the map is already in the campaign's Collection, it appears in `list_scene_build_inputs` with `kind: "terrain"`. Place it with a `collection` asset source.
- Otherwise call `resolve_prepared_map` (by `libraryItem` or `asset`) to get its `libraryItemId`, and place it through an adventure package, which installs a personal map into the campaign. That flow belongs to `prepare-outset-adventures`. A newly installed map is centered at world `[0,0,0]` unless the package gives a transform.

Finalizing a map does not store a physical scale. Set `feetPerGridUnit` and `distanceDisplayUnit` in the scene's `environment`.

## Grid calibration

Four separate things, each with its own field in the blueprint `environment`:

| Field | Meaning |
| --- | --- |
| `gridTopology` | `square`, `hex-pointy` or `hex-flat`. |
| `gridLineSpacing` | World distance between adjacent cell centers. For hexes this is not the radius or the edge length. |
| `gridOrigin` | Where the lattice is anchored. Changes alignment, not scale. |
| `feetPerGridUnit` | Physical distance of one step. `distanceDisplayUnit` (`ft` or `mi`) only changes how it is shown. |

Procedure for a map already placed in the scene:

1. Collect evidence from the original image and the source text: a printed grid, a labeled scale bar, a stated distance per square or hex, and the start landmark. Treat the scene's current values as claims to check.
2. Printed grid: project several grid corners (square) or hex centers with `pixelToWorld`. Their spacing in world units is `gridLineSpacing`; one real corner or center is `gridOrigin`.
3. Scale bar: project both ends. With world length `L`, labeled distance `D` feet and distance per cell `F`: `gridLineSpacing = L * F / D`. If the printed cell spacing `S` is the authority instead: `feetPerGridUnit = D * S / L`.
4. A scale bar with no printed grid and no stated distance per cell does not fix the grid. Keep the existing density or ask the user which travel unit they want.
5. With no labeled scale at all, tell the user the scale is approximate.
6. Never change a stated distance per cell to make the overlay look better.
7. Preview a blueprint that contains only the `environment` change. Check that `L / gridLineSpacing` equals `D / feetPerGridUnit`, and that the whole map's implied size is plausible.
8. Show the user `D`, `F`, `L`, the derived spacing, the topology and the origin anchor along with the diff.
9. After apply, run `inspect_scene` with the `top` view at whole-map scale and at the start area.

A new map cannot be projected until it exists in the scene. Place it first using its exact aspect ratio, tell the user the scene is not yet calibrated, apply, then calibrate in a second approved build.

For a travel map without a grid, anchor a hex center on a landmark icon, not on its label.

## Map-linked content

- A `mapUv` point always belongs to one map entity. Never reuse a point projected through one map on another.
- Blockers detected from a map carry a `source` naming that map and their `mapUv` endpoints. Blockers you author in a blueprint are plain `worldStart` and `worldEnd` segments with no map link.
- Doors drawn on a map image, traps and spatial notes have their own tools and anchor rules. See `add-outset-traps-loot-and-doors`.

## Movement checks

`inspect_scene_navigation` explains whether an existing creature can walk to a point in a saved scene. It does not accept a pending build.

```json
{ "campaignId": "cmp_41c2", "sceneId": "scn_chapel", "expectedRevision": "rev_59",
  "entityId": "ent_ghoul_a", "worldTarget": [7.5, 0, 2], "targetElevationLevel": 0 }
```

Read `status` (`reachable`, `partial`, `blocked`), `route`, `clearance`, `directPathPropIds`, `directPathBarrierIds` and `propsPreventRequestedRoute`. That last flag is true only when removing ordinary prop collision would restore the route. A prop on the straight line does not prove there is no way around. The check ignores encounter movement budgets and flight. Limits: 2,500 entities and a target within 200 grid units.

Set `blocksMovement: false` on small decorative props unless they are meant to be obstacles.
