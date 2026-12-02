# Planning and profiles

Read this before `plan_terrain_kit` and `create_terrain_kit`. The choices here are fixed for the life of the draft.

## Contents

- Construction profile
- Generation profile and heights
- Choosing templates
- Outdoor kits
- Writing the style brief
- What the plan tells you about cost

## Construction profile

`constructionProfile` sets the building style and the required pieces.

| Value | Use for | Required pieces |
| --- | --- | --- |
| `masonry` | Stone or brick dungeons and buildings | Floor 1×1, straight wall 1, 90° corner, open arch |
| `natural-cave` | Caves with rough walls | Same as masonry |
| `timber-frame` | Wooden buildings | Same as masonry |
| `outdoor` | Grass, dirt paths, roads and rocks, no walls | Grass 1×1, straight path, straight road, small rock |

The dungeon profiles cannot select outdoor templates, and `outdoor` cannot select dungeon templates. Omitting `constructionProfile` in `plan_terrain_kit` plans the dungeon minimum; `create_terrain_kit` requires it.

## Generation profile and heights

Pass `generationProfile` as `{ "schemaVersion": 1, "technique": "shared-surfaces", "height": "residential" }` or with `"height": "tall"`.

With this profile, the kit gets approved material master images, and the supported components are built from those masters on exact geometry. Those components cost zero credits and need no per-piece reference. Components that are not supported use paid model generation with a 2D reference each.

| Height | Wall clearance | Door clearance | Floor thickness | Floor to floor |
| --- | --- | --- | --- | --- |
| `residential` | 9.5 ft | 7.5 ft | 0.4 ft | 9.9 ft |
| `tall` | 10 ft | 8 ft | 0.4 ft | 10.4 ft |

One local unit is five feet. Footprints are the same for both heights.

Built from masters: floors (including diagonal and curved backfills), straight walls, corners, diagonal and curved walls, raised platforms, single and double doors, secret walls, portcullises, straight stairs, and all outdoor ground tiles. Generated as models: the open arch (a required piece), T and cross junctions, trapdoor, pillar, bridge, fences, prison bars and their gates, dressing and rocks. The plan's per-component `method` is the authority for a given selection.

Use the profile for every new kit. Omit it only to keep the original catalog dimensions with every component generated as an individual paid model. An `outdoor` kit always uses shared surfaces at `residential` height, in the plan and in the draft, whatever profile you pass.

Masters give regular, bounded silhouettes. They do not produce projecting rock relief or irregular wall tops. Tell the user this when they ask for a rough cave look.

## Choosing templates

`get_terrain_creator_catalog` lists every template with its id, display name, category, footprint and whether it is required. `templateIds` in a plan or create call are the optional additions; required pieces are always included. Unknown or duplicate ids fail.

Pick with the scene builder in mind:

- **Floors.** Add 2×2 and 4×4 floors. Room layouts use larger floors where they fit, which lowers piece counts in a scene.
- **Walls.** Add the 2 and 4 unit straight walls for the same reason. Rooms need the 90° corner, which is required.
- **Half and quarter unit walls, compact corners, T and cross junctions.** Add them when interior walls must branch or end inside a room.
- **Openings.** The open arch is required. Add the single door for ordinary rooms; double door, portcullis and secret wall as the adventure needs. Fence and prison-bar sections pair with their matching gates.
- **Vertical features.** Stairs, trapdoor, platform, bridge and pillar.
- **Curves and diagonals.** Each curved or diagonal wall pairs with its floor backfill. Select both.
- **Dressing.** Rubble, crates and barrels, chest, altar, brazier. These are placed as ordinary props once installed.

A piece with moving parts has more than one component (a single door has a frame and a leaf). Component count, not piece count, limits a batch: `estimate_terrain_generation` and `generate_terrain_pieces` accept at most 25 piece ids whose components total at most 25. Split larger selections. The guided flow batches the initial pieces itself.

You can add pieces later with `add_terrain_kit_pieces`, but only after the kit reaches stage `review`, so choose the full set now when you know it.

## Outdoor kits

Paths occupy 2×2 cells with a one-cell route. Roads occupy 4×4 cells with a two-cell route. Both include grass shoulders. Straight pieces connect north to south, bends north to east, T-junctions north, east and west, and endpoints run from north to a rounded center. Rotate pieces to orient the route.

All ground pieces are fully walkable and have no barriers. Rocks behave as ordinary props and do not block sight on their own.

The kit has three masters: `grass-master`, `path-master`, `road-master`. Approve them together.

## Writing the style brief

`stylePrompt` describes materials and finish shared by every piece: stone type, color, wear, mortar, wood, metal. Keep it about material. Do not put camera framing, scene composition or "texture swatch" wording in it; that wording leaks into piece references and distorts their geometry. Do not describe structure either. The catalog fixes each piece's dimensions, connectors and barriers, and style never replaces them.

`description` says what the kit is for. `name` is at most 100 characters; `description` and `stylePrompt` are at most 2,000 each.

## What the plan tells you about cost

`plan_terrain_kit` returns `pieceCount`, `componentCount`, and under `generation` the `sharedSurfaceComponentCount`, `generatedModelComponentCount` and a `billing` sentence. It does not return prices. Prices come from the estimate tools at each stage:

1. `estimate_terrain_guided_artifact` for the `mock-scene`.
2. `estimate_terrain_guided_approval` before each approval, for the work that approval starts. Approving the masters starts the 2D references for generated-model components, and that estimate covers those references only.
3. `estimate_terrain_generation` for selected pieces. It prices a reference and a model for each generated-model component as separate `components` entries, so its "3D asset generation" entry is the cost of the model work that `approve_terrain_references` starts. It is refused until the masters are approved.

Tell the user up front that a kit is paid in several steps, each with its own estimate. Shared-surface components estimate at zero; the guided images and generated models carry the cost.
