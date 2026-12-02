# Coordinates and maps

Read this before any position, map upload or grid calibration.

## Contents

1. [Coordinate rules](#coordinate-rules)
2. [Creatures and the ground](#creatures-and-the-ground)
3. [Projection](#projection)
4. [Map upload](#map-upload)
5. [Place an uploaded map](#place-an-uploaded-map)
6. [Grid calibration](#grid-calibration)
7. [Map-linked content](#map-linked-content)
8. [Movement checks](#movement-checks)

## Coordinate rules

- `+X` is right, `+Y` is up, `+Z` is down the map as seen from above.
- Both coordinate spaces are absolute world coordinates. Saved creature entities declare `world-v2` with `position` at the feet; everything else declares `world-v1`. Read the space on each entity; do not rewrite it.
- Entity transforms are `[x,y,z]`. Horizontal points and segments, such as blocker endpoints and `gridOrigin`, are `[x,z]`.
- A map entity's position is its world center. Image pixels and `mapUv` start at the image's top-left corner, so pixel `[0,0]` is not world `[0,0]`. `get_scene` returns each map's `worldCorners` and `worldBounds`.
- `gridOrigin` is a world `[x,z]` point and `gridLineSpacing` is a world distance. The grid is a measuring and snapping overlay; changing it does not move or resize placed content.
- Physical distance is `worldDistance / gridLineSpacing * feetPerGridUnit`.
- `elevationStepWorld` is the world height of one floor. It is independent of grid spacing.
- Blueprints take world coordinates, not grid coordinates. On a square grid, grid point `[c,r]` is world `gridOrigin + [c,r] * gridLineSpacing`, and a cell's center is half a spacing further on both axes. The exception is `draft_modular_dungeon_blueprint`, which takes grid cells and returns world transforms.

## Creatures and the ground

Creatures stand on the scene's collision world: every prop and ordinary terrain piece with a collider, and every modular walkable surface. Nothing is flagged as walkable; a table is as solid as a floor. An empty scene has a ground plane at height 0.

- A blueprint gives a monster `horizontalPosition` `[x,z]`; the server works out its Y from the ground there.
- `altitude` is world units above that ground, not above zero. A monster on a second-floor balcony has altitude 0.
- `elevationLevel` selects the creature's floor. Where surfaces stack, a new creature lands on the highest walkable surface of that floor.
- On an update, omitting `altitude` keeps the current height above the ground. Do not zero altitudes in bulk: a positive altitude can be a deliberate flyer.

To confirm grounding, run `inspect_scene` with a `low` view focused on the creature. Each creature in the result has `grounding` with `altitude`, `support` and `contactAnchorWorld`. A `support.status` of `unresolved` means nothing lies beneath it on its floor or a collider is not ready; fix it.

## Projection

Use `project_scene_coordinate` to convert between image pixels, `mapUv` and world; map rotation and scale are easy to get wrong by hand. It needs a map entity already in the scene.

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

Image bytes never travel in a tool call.

1. Read the file's pixel size, exact byte length and lowercase hex SHA-256. Limit: 7,340,032 bytes; PNG, JPEG, WebP or GIF.
2. `begin_map_upload` with a fresh UUID `operationId`, `fileName`, `mimeType`, `byteLength`, `sha256`, and optionally `name`, `naturalWidth` and `naturalHeight` (the pixel size).
3. Send the raw bytes with the returned `method` (`PUT`) to `uploadUrl` with the returned `headers`, before `expiresAt`. The URL is a short-lived credential: do not print it or save it.
4. `complete_map_upload` with `uploadId`. It returns a `draftId`.
5. `finalize_map_import` with `draftId`, `name`, `widthUnits` and `heightUnits`. These two are the map's placed width and depth in world units, up to 200 each; without them a map is 30 by 20. Keep the image's aspect ratio. When the user gives the printed grid's pixels per square, use `naturalWidth / pixelsPerSquare` and `naturalHeight / pixelsPerSquare`: each printed square is then one world unit, which is one grid square at the default spacing. The result's `item.id` is the map's `libraryItemId`.

```json
{ "operationId": "0b6f6d0e-1c52-4d0a-9a44-6b0a3f1f8c2e", "fileName": "chapel.png", "mimeType": "image/png",
  "byteLength": 2483911, "sha256": "9f2c1d0b7a6e5f4c3b2a19080706050403020100ffeeddccbbaa998877665544",
  "name": "Drowned Chapel", "naturalWidth": 3200, "naturalHeight": 1800 }
```

Repeating `begin_map_upload` with the same `operationId` and input is a safe retry. Finalizing twice returns the first result.

`detectWalls: true` asks an AI to find walls. It is the only paid part: it needs `assets:generate` and spends credits, so get the user's approval first. The default is `false`.

Finalizing stores no physical scale, and a build does not copy the optional `grid` argument into a scene. Set the grid in the scene's `environment`.

## Place an uploaded map

The finalized map is a personal asset. A build places only campaign Collection items, so add it to the campaign first.

1. `add_asset_to_campaign` with a fresh UUID `submissionId`, the `libraryItemId` and the `campaignId`. For an older personal map, `resolve_prepared_map` returns its `libraryItemId`.
2. Poll `get_asset_installation` with the returned `id` until `status` is `ready` or `failed`. Keep `targetCollectionItemId`. The map now also appears in `list_scene_build_inputs` as a `terrain` item.
3. Preview a blueprint that places it and sets the grid. This map is 2800 by 2100 pixels with 70 pixels per printed square, finalized at 40 by 30, at 5 feet per square:

```json
{
  "version": 2,
  "coordinateSpace": "world-v1",
  "target": { "kind": "new", "campaignId": "cmp_41c2", "label": "Goblin Cave" },
  "assets": [ { "key": "asset.cave-map", "source": { "kind": "collection", "collectionItemId": "<targetCollectionItemId>" } } ],
  "entities": { "create": [ { "key": "terrain.cave-map", "assetKey": "asset.cave-map",
    "patch": { "worldPosition": [0, 0, 0],
      "visibility": { "audience": "everyone", "selectedMemberIds": [], "gmPresentation": "normal",
        "playerMechanics": { "collision": false, "sightBlocking": false, "lighting": false } } } } ] },
  "environment": { "gridTopology": "square", "gridLineSpacing": 1, "gridOrigin": [-20, -15],
    "feetPerGridUnit": 5, "distanceDisplayUnit": "ft" }
}
```

`gridOrigin` is the map's top-left corner, its center minus half its width and depth, when the printed grid starts at the image edge. If the print has a margin, shift the origin by `marginPixels / pixelsPerSquare`.

4. Show, apply and follow the build as usual. Then read `get_scene`: the map's `worldBounds` must span 40 by 30. Project two neighboring printed corners with `pixelToWorld`; they must land one unit apart. If not, use the calibration procedure below.

To place a personal map as part of a multi-scene adventure package, see `prepare-outset-adventures`.

## Grid calibration

Four separate things, each with its own field in the blueprint `environment`:

| Field | Meaning |
| --- | --- |
| `gridTopology` | `square`, `hex-pointy` or `hex-flat`. |
| `gridLineSpacing` | World distance between adjacent cell centers. For hexes this is not the radius or the edge length. |
| `gridOrigin` | Where the lattice is anchored. Changes alignment, not scale. |
| `feetPerGridUnit` | Physical distance of one step. `distanceDisplayUnit` (`ft` or `mi`) only changes how it is shown. |

Procedure for a map already placed in the scene:

1. Collect evidence from the original image and the source text: a printed grid, a labeled scale bar, a stated distance per square or hex. Treat the scene's current values as claims to check.
2. Printed grid: project several grid corners (square) or hex centers with `pixelToWorld`. Their spacing in world units is `gridLineSpacing`; one real corner or center is `gridOrigin`.
3. Scale bar: project both ends. With world length `L`, labeled distance `D` feet and distance per cell `F`: `gridLineSpacing = L * F / D`. If the printed cell spacing `S` is the authority instead: `feetPerGridUnit = D * S / L`.
4. A scale bar with no printed grid and no stated distance per cell does not fix the grid: ask the user which unit they want. With no labeled scale at all, tell the user the scale is approximate. Never change a stated distance per cell to make the overlay look better.
5. Preview a blueprint that contains only the `environment` change. Check that `L / gridLineSpacing` equals `D / feetPerGridUnit`, and that the whole map's implied size is plausible.
6. Show the user the measured values, the derived spacing, the topology and the origin along with the diff.
7. After apply, project a few printed corners again (`pixelToWorld`, then `worldToGrid`). On a square grid they must come back as whole numbers.

A map cannot be projected until it is in the scene. When you do not know its pixels per square, place it at its exact aspect ratio, tell the user the scene is not yet calibrated, apply, then calibrate in a second approved build.

## Map-linked content

- A `mapUv` point always belongs to one map entity. Never reuse a point projected through one map on another.
- Doors drawn on a map image, traps and spatial notes have their own tools and anchor rules. See `add-outset-traps-loot-and-doors`.

## Movement checks

`inspect_scene_navigation` explains whether an existing creature can walk to a point in a saved scene. It does not accept a pending build.

```json
{ "campaignId": "cmp_41c2", "sceneId": "scn_chapel", "expectedRevision": "rev_59",
  "entityId": "ent_ghoul_a", "worldTarget": [7.5, 0, 2], "targetElevationLevel": 0 }
```

Read `status` (`reachable`, `partial`, `blocked`), `route`, `clearance`, `directPathPropIds`, `directPathBarrierIds` and `propsPreventRequestedRoute`. That last flag is true only when removing ordinary prop collision would restore the route. A prop on the straight line does not prove there is no way around. The check ignores encounter movement budgets and flight.

Set `blocksMovement` to false on small decorative props unless they are meant to be obstacles.
