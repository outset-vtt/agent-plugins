# Composition and placement

Read this when dressing a scene with props, fitting models, placing lights, working across floors, or judging a render.

## Contents

1. [Compose for the tabletop camera](#compose-for-the-tabletop-camera)
2. [Inspection requests](#inspection-requests)
3. [Measured bounds and prop fit](#measured-bounds-and-prop-fit)
4. [Supports and clearances](#supports-and-clearances)
5. [Lights at visible sources](#lights-at-visible-sources)
6. [Multi-level scenes](#multi-level-scenes)
7. [Render, change, compare](#render-change-compare)
8. [Room walkthrough](#room-walkthrough)

## Compose for the tabletop camera

Players see the scene from above and at a distance. Design for that view.

- Pick one main landmark that reads from the overview, then give each other room its own smaller landmark.
- Decide the arrival view, the route to the focal point and where tokens can stand around it before you scatter small props.
- Size rooms for their activity. An oversized room makes ordinary furniture vanish in the overview. Try a tighter room before enlarging every prop.
- Group dressing by function: a writing desk with its chair and candle, a supply corner, a cooking area. Leave open floor between groups. Do not line every wall evenly with one of each asset.
- Keep doors, the working side of tables, chests, levers and altars reachable, with a free cell to stand in.
- Give each keyed room at least one object that tells the players what the room is.
- Use irregular outlines where the setting calls for them. A varied footprint does more for a cave than rubble scattered in a rectangle.

## Inspection requests

`inspect_scene` takes one `request` object. Load `contract: "sceneInspection"` with `get_authoring_payload_schema` before the first call. It is read-only, free, and limited to the campaign's DM.

| Field | Values |
| --- | --- |
| `target` | `{ kind: "scene", campaignId, sceneId, expectedRevision }` or `{ kind: "build", buildId, expectedPreviewHash }` |
| `output` | `images` (default, 1024 by 768 PNGs) or `bounds` (measurements only, much cheaper) |
| `views` | Up to three of `overview`, `top`, `low`. Default `overview` and `top`. |
| `camera` | Custom `position`, `target`, `fovDegrees` (15 to 80) in place of `views` |
| `focus` | `{ kind: "entities", entityIds }` (up to 50) or `{ kind: "region", min, max }` |
| `isolate` | Hide everything outside the focus. Needs a `focus`. |
| `activeElevationLevel` | The floor to show as active. Default 0. |
| `overlays` | Any of `bounds`, `labels`, `mechanics`, `lights`, `collision` |
| `quality` | `performance`, `balanced` (default), `quality` |

The result lists `cameras` (reuse them for before and after shots), `entities` with measured `bounds`, `missing`, `warnings` and `complete`.

Limits of the render: it is a static authoring view. Weather animation, sky decoration, map images and video, creature HUD and live gameplay overlays are not drawn. Skinned or morph-animated models are rejected. Use it for geometry, placement, materials and lights; ask the user to look in the app for the rest.

## Measured bounds and prop fit

An ordinary prop is drawn at its model's own normalized dimensions times `scale`. Its `size` does not stretch the model. `size` is the gameplay footprint: movement, selection, reach and sight blocking use a box of `size` times the entity's grid scale, aligned to the world axes, whatever the model's yaw or visual scale. A model and its footprint can therefore disagree.

1. Place one instance of a new model and run `inspect_scene` with `output: "bounds"` and a `focus` on it.
2. Read its measured `bounds`. Check the long axis, which face is the front, and where its base sits. A prompt that asked for a front direction does not prove the saved model faces that way.
3. Choose `rotation` and `scale` so it reads correctly beside a Medium creature.
4. Inspect again and copy `suggestedSize` into the prop's `size`. It matches the measured world-axis footprint, including any offset from the entity origin. Re-measure after any later rotation or scale change.
5. Record the tested rotation for that asset before repeating it. Similar models can have opposite fronts.

Modular pieces are the exception: they are fitted to their template. Leave their `size` and `scale` alone.

To stack one object on another (a candle on a table), measure the table's top from its `bounds`. Do not compute it from `position` plus `size`.

## Supports and clearances

Look from `top` and from `low`, and check:

- floor seams, wall ends, corners and thresholds have no visible gaps;
- feet and bases touch the floor; hanging objects connect to a post, bracket or chain;
- furniture faces its working space, and chairs clear their tables;
- a door or gate clears furniture in both its open and closed positions;
- solid props block where they look solid, and thin decoration has `blocksMovement: false`;
- stairs and platforms have a plausible approach.

The `collision` overlay draws solid prop footprints in pink and creature clearance in cyan on the active floor.

## Lights at visible sources

Every enabled light sits at something the players can see: a torch, lantern, brazier, window, glowing crystal. Do not attach a light to an unrelated prop to fake a source, and do not raise ambient light in place of authored sources.

- Plan one focal light, a few quieter supporting lights, and small accents. Low candles need less `intensity` than tall torches or they burn white spots into the floor.
- The source point is the light's `anchor`: fractions of the fitted model's X, Y and Z extent. With no anchor on the entity, the asset's saved anchor applies, and then a point just above the model's top center. Put it at the flame, slightly clear of solid geometry.
- Inspect with `overlays: ["lights"]`. Each lit entity returns `light.anchor`, `light.position`, `light.source` (`instance`, `asset` or `automatic`), `localBounds`, `requestedShadow`, `castsShadow` and warnings. A warning that the source is inside the model bounds is a hint to look closer, not proof it is buried.
- `castShadow: true` is for a few deliberate key lights. `balanced` renders two shadow-casting lights and `quality` four, strongest first. `performance` renders none. Check the scene still reads without shadows.
- If the fixture's own bowl throws a black disk on the floor, set `fixtureShadows: false` before you move the source away from the flame.
- Keep the scene's `ambientLightMode` when the request is about looks. It governs what tokens can see. Use `environment.visualFill` (`color`, `intensity` 0 to 1) to make dark surfaces readable to the eye. Tell the user about any change to `ambientLightMode`, `brightRangeFeet` or `dimRangeFeet`.

Compare lighting options in one call with `lightingVariants`. Nothing is saved.

```json
{ "request": {
  "target": { "kind": "scene", "campaignId": "<campaignId>", "sceneId": "<sceneId>", "expectedRevision": "<revision>" },
  "views": ["overview"], "overlays": ["lights"],
  "lightingVariants": [
    { "key": "current", "lights": [] },
    { "key": "warm-key", "visualFill": { "color": "#2a3550", "intensity": 0.25 },
      "lights": [ { "entityId": "<brazier entityId>", "patch": { "intensity": 1.6, "castShadow": true } } ] }
  ] } }
```

Up to three variants and six frames in total. Always include an unchanged variant. Each frame is labeled with its variant key. The result's `lightingComparisons` holds, for each variant, the `environment` and `entities.update` entries to copy into a blueprint for the winner. Preview and apply that blueprint as usual.

`set_asset_light_anchor` saves an anchor on a personal asset for future placements. Copies already placed in a campaign do not change.

## Multi-level scenes

- Each entity has an integer `elevationLevel`. Blockers, lights and fog work per level.
- Set `activeElevationLevel` when inspecting an upper or lower floor. Other levels fade, and only the active level's lights count.
- Give every level change a real connection: stairs, a ramp, a ladder or a trapdoor.
- A prop's `worldPosition` Y is absolute. On an upper floor, measure the floor surface from the terrain's `bounds` and place the prop there.
- Monsters need no Y. Name their `elevationLevel` and they stand on that floor's ground.

## Render, change, compare

1. Start with `output: "bounds"` for sizes.
2. Render the whole scene, then the main landmark, then a close `low` view of each join or contact you changed.
3. Write down each problem with its view. Fix the largest composition problem first.
4. Preview and apply the change, re-read the scene, and render with the same `cameras`.

`isolate` removes neighboring geometry and its lights. Use it to diagnose contact or orientation, then check again in context; an isolated view says nothing about the scene's lighting. If a render times out or fails, do not repeat the same request. Narrow the `focus`, or use `bounds`, and tell the user which views are still unchecked.

## Room walkthrough

Before calling a scene finished, look at each room from its entrance:

- the focal object faces the approach;
- fixtures are supported;
- there is a free cell at each thing meant to be used;
- doors work in both states;
- every light has a visible source and the right `enabled` state;
- the route in and out is clear.

Mark each room pass, fail or not checked. Report rooms you could not check as not checked.
