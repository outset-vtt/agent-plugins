# Modular dungeons

Read this when building rooms and corridors from an installed terrain kit, changing terrain you built earlier, or rebuilding a 2D battle map as 3D terrain.

## Contents

1. [Kit identity](#kit-identity)
2. [Draft call](#draft-call)
3. [What the draft returns](#what-the-draft-returns)
4. [Walls, openings and secret doors](#walls-openings-and-secret-doors)
5. [Levels](#levels)
6. [Terrain regions and replacement](#terrain-regions-and-replacement)
7. [Rebuilding a 2D map in 3D](#rebuilding-a-2d-map-in-3d)
8. [Completion checks](#completion-checks)

## Kit identity

Call `list_scene_build_inputs` with `modularOnly: true` and page to the end. Each modular item carries:

- `terrainKit`: `kitId`, `kitVersionId`, `pieceId`, `componentId`, `componentRole`.
- `entityDefaults.modularTerrain`: `gridFootprint`, `dimensions`, `sockets`, `barriers`, `surfaces`, `interactions` and the piece's components.

Rules the server enforces:

- All pieces in one draft come from the same `kitVersionId`.
- Select one installed copy of each `pieceId`. Two copies of the same piece are rejected.
- A modular piece is locked to its template. Do not send `scale` or `size` for it.
- Drafting needs a square grid.

Read the footprints before you design. Do not infer a piece from its name. If the list is empty, no kit is installed in this campaign: `install_terrain_kit` installs an owned or purchased kit (scope `marketplace:install`), and `create-outset-terrain-kits` covers making one.

## Draft call

`draft_modular_dungeon_blueprint` is read-only. You give it rectangles in grid cells; it unions them into a floor, walls the perimeter, places corners, and packs the largest floors and straight walls that fit. Pass every floor size and wall length the kit has, because only the pieces it uses become blueprint assets.

```json
{
  "target": { "kind": "new", "campaignId": "<campaignId>", "label": "Drowned Chapel" },
  "collectionItemIds": ["<floor 1x1 id>", "<floor 2x2 id>", "<floor 4x2 id>", "<wall 1 id>", "<wall 2 id>", "<wall 4 id>", "<corner id>", "<door id>"],
  "rooms": [
    { "key": "room.nave", "x": 0, "z": 0, "width": 6, "depth": 4 },
    { "key": "room.passage", "x": 6, "z": 1, "width": 3, "depth": 2 }
  ],
  "openings": [
    { "key": "door.north", "start": [2, 0], "end": [3, 0], "collectionItemId": "<door id>" }
  ],
  "elevationLevel": 0
}
```

- `x` and `z` are the rectangle's corner with the smallest values (the schema calls it lower-left). The room covers `x` to `x + width` and `z` to `z + depth`, and `+Z` is down the map, so the `z` edge is the top wall seen from above. Overlapping rectangles are merged. Touching rectangles join with no wall between them.
- Limits: 50 rooms, 100 wall runs, 100 openings, 100 Collection items, room sides up to 40 cells.
- Half-cell coordinates need `coordinateResolution: 0.5`, and then every coordinate must be a multiple of 0.5.
- For an existing scene use `target.kind: "existing"` with `sceneId` and the `baseRevision` from `get_scene`. The draft uses that scene's grid calibration. A changed scene returns a conflict; reload and draft again.
- `environment` accepts the same patch as a blueprint.

## What the draft returns

- `blueprint`: a complete `SceneBuildBlueprintV2` with world transforms, ready for `preview_scene_build`. It declares a `terrainRegion` listing every compiled placement key.
- `stats`: `floorCells`, `connectedFloorRegions`, `floorPlacements`, `straightWallPlacements`, `cornerPlacements`, `openingPlacements`, `entityPlacements` and wall edge counts.
- `warnings`: overlap and disconnected-floor notes.

Check `connectedFloorRegions`. More than one means two floor areas do not touch; add a corridor rectangle if they should. This measures floor adjacency only. It does not prove a creature can pass the walls and doors.

Then add your own assets and `entities.create` entries (props, lights, monsters) to the returned blueprint. Do not add their keys to `terrainRegion.placementKeys`; that list owns only the compiled pieces. Do not hand-edit the compiled transforms. To change the layout, change the rooms and draft again.

The draft fails if the result needs more than 2,500 placements. Add larger floor and wall pieces to the palette or split the dungeon into several regions.

## Walls, openings and secret doors

- `wallRuns` add interior walls: axis-aligned `start` and `end` grid points. They merge with the automatic perimeter.
- An opening replaces exactly one unit wall edge with a one-unit opening or door piece. Its `start` and `end` must match an edge that exists in the drafted walls, either on the perimeter or in a wall run. One opening per edge. The piece must also be listed in `collectionItemIds`, be one unit wide, and carry the tag `opening` in its `entityDefaults.tags`.
- `reverse: true` turns the piece 180 degrees to flip which way it faces or swings.
- Two rooms that touch share no wall. To put a door between them, leave the rectangles touching and add a wall run along the shared line, then an opening on one edge of it.

Secret doors:

- Use the kit's own secret or sliding panel piece as the opening when its `gridFootprint` is one unit wide and it has the `opening` tag. A wider secret wall (two units in some kits) is rejected as an opening; tell the user and offer a one-unit door there instead.
- Trace the secret entrance from the public side first, then place the hidden room. If a short dead-end spur encloses unused space, try fitting the hidden room into that space behind a shared wall.
- Inspect the closed panel next to ordinary wall bays from both sides with a `low` view. Stone courses, trim and coping must line up, with no gap or light leak.
- Check the open leaf clears furniture and blockers.
- Open, closed, locked and concealed state, keys and the clue that reveals the door belong to `add-outset-traps-loot-and-doors`.

## Levels

`elevationLevel` on the draft places the whole region on that floor. Vertical spacing between floors is the scene's `elevationStepWorld`, which is independent of grid spacing. Build each floor as its own draft and its own build, so each is a separate region. Place stairs, ramps, ledges and bridges before props. Sight blockers, lights and fog are per level.

## Terrain regions and replacement

The build id of an applied draft identifies its terrain region. Keep it; it is the handle for later edits.

1. Call `get_terrain_region` with that `buildId`. It returns the saved blueprint, the current scene revision, the placement-to-entity mapping and each member's state: `unchanged`, `modified`, `missing` or `referenced`.
2. A region is replaceable only when every member is `unchanged`. `modified` means someone edited the piece. `referenced` means a note, trap, loot container, interaction, blocker or encounter points at that exact piece. Repair those on purpose; references are never moved to new geometry for you.
3. Draft the new footprint with the same existing scene, the current revision, the same kit palette, and `replacesBuildId`. The returned blueprint lists every old member in `entities.remove`.
4. Preview, show and apply as usual. Old removals and new placements both count toward the 2,500 limit, so keep regions small enough to replace in one build.
5. Keep the new build id. Props and creatures you placed stay where they were; check they still stand on floor.

Terrain placed by hand, or by a build without a `terrainRegion`, cannot be adopted as a region.

## Rebuilding a 2D map in 3D

Treat the source map as geometry and art direction, not a list of room names.

1. **Whole map.** Record grid scale, north, the entrance, the room and corridor graph, loops, secret routes and levels.
2. **Each room.** Look at every room and corridor on its own crop, with a cell or two of context. Record floor cells, wall edges, doors, columns, pits, stairs, fixed furniture, light sources, cover and where creatures start.
3. **One grid.** Put all rooms on one shared grid. A doorway belongs to both rooms and must resolve to one edge.
4. **Trace before filling.** Keep notches, offset doors, widening corridors and bottlenecks. Build an irregular cave from many small rectangles and half-cell steps along its edge. A single large rectangle is not a faithful cave.
5. **Narrow means narrow.** Do not fill a wide rectangle and narrow it with props.
6. **Draft, then dress.** Add height, cover, fixtures and lights after the terrain compiles. Extra detail must support the map's function; do not add routes, hard cover or hazards that change the fight.
7. **Repair by room.** Compare the render with the source room by room. Fix only the rooms that differ.

If the kit has no piece for a shape the source needs (curves, diagonals, stairs, bridges), say so and get the user's choice: another kit, generated pieces, or an accepted simplification. Do not downgrade without telling them.

## Completion checks

- Every source room, corridor, loop, entrance and secret route exists.
- Every unwalled floor edge is a deliberate opening, door, bridge edge or ledge.
- The rally point sits on walkable floor just inside the real entrance, clear of doors, props and monsters. It is the marker tagged `rally-point`.
- `inspect_scene` with the `mechanics` overlay shows barriers and surfaces where the walls and floors are drawn.
- `inspect_scene_navigation` reaches each required room from the entrance.
- The total entity count is reported to the user.
