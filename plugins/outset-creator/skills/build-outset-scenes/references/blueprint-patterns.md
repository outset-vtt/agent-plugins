# Blueprint patterns

Read this when writing a `SceneBuildBlueprintV2`. Load the strict schema first with `get_authoring_payload_schema` and `contract: "sceneBlueprint"`. Placeholders in angle brackets stand for ids you read from the server.

## Contents

1. [Shape and limits](#shape-and-limits)
2. [Entity patch fields](#entity-patch-fields)
3. [New scene](#new-scene)
4. [Existing-scene merge](#existing-scene-merge)
5. [Ranges](#ranges)
6. [Lights](#lights)
7. [Environment](#environment)
8. [Locks on the map](#locks-on-the-map)
9. [Scene settings and order](#scene-settings-and-order)

## Shape and limits

Top-level fields: `version: 2`, `coordinateSpace: "world-v1"`, `target`, and any of `assets`, `entities`, `environment`, `blockers`, `audio`, `encounter`, `interactions`, `terrainRegion`.

- `target` is `{ kind: "new", campaignId, label }` or `{ kind: "existing", campaignId, sceneId, baseRevision }`. `baseRevision` is the `revision` from `get_scene`.
- Keys match `^[a-zA-Z0-9._-]{1,80}$`. Keep them stable across preview, refresh and retry, because the server derives entity ids from them. Use names such as `prop.brazier-north`.
- Every asset key must be used by a placement or an audio layer, unless it sets `retainInCollection: true`.
- Limits per blueprint: 100 assets, 2,500 combined entity creates, updates and removals, 1,000 blocker operations, 250 encounter operations, 50 interactions. Split a larger scene into several builds.
- A blueprint cannot create characters, NPCs or portals, change ownership, start an encounter, or write fog, chat or dice. The only creatures it places are monsters.

Asset sources:

| `source.kind` | Fields | Notes |
| --- | --- | --- |
| `collection` | `collectionItemId` | The `id` of an item from `list_scene_build_inputs`. Free. |
| `generate` | `generationKind`, `prompt` | Paid. Kinds: `scene`, `monster`, `prop`, `music`, `atmosphere`, `sfx`. Audio kinds accept `durationSeconds` and `loop`. A monster accepts `monsterStatBlock`. |

Write generation prompts that describe the reusable object, not where it stands. Placement belongs in the entity patch.

## Entity patch fields

| Field | Use |
| --- | --- |
| `worldPosition` | `[x,y,z]` for props, terrain, markers. Rejected for creatures. |
| `horizontalPosition`, `altitude` | Creatures only: `[x,z]` and height above the ground there. New creatures default to altitude 0. |
| `rotation` | `[x,y,z]` in radians. Yaw is the Y value: `[0, 1.5708, 0]` is a quarter turn. |
| `scale`, `size` | Ordinary entities only. Modular pieces reject both. |
| `elevationLevel` | Integer floor. |
| `visibility` | Required on create. See below. |
| `blocksMovement` | Whether the entity is solid for movement. |
| `light` | See [Lights](#lights). |
| `name`, `tags`, `creatureSize`, `disposition`, `mirroredX` | As named. `disposition` is `friendly`, `neutral` or `hostile`. |

`visibility` on a create is explicit so a build never reveals something by accident:

```json
{ "audience": "everyone", "selectedMemberIds": [], "gmPresentation": "normal",
  "playerMechanics": { "collision": true, "sightBlocking": true, "lighting": true } }
```

For a hidden entity set `audience` to `gmOnly`, add a `concealmentReason` of `trap`, `invisible`, `secret`, `reward` or `other`, and set `gmPresentation` to `ghosted`. The `selectedMembers` audience needs at least one member id.

An item's `placementUnits` decides scale. `grid` snapshots the scene's current grid spacing into the entity, and `absolute` uses scale 1. Later grid edits resize neither.

## New scene

A chamber with a ready brazier, a generated altar, one hostile monster, a sight blocker and a dark environment:

```json
{
  "version": 2,
  "coordinateSpace": "world-v1",
  "target": { "kind": "new", "campaignId": "<campaignId>", "label": "Drowned Chapel" },
  "assets": [
    { "key": "asset.brazier", "source": { "kind": "collection", "collectionItemId": "<brazier collectionItemId>" } },
    { "key": "asset.ghoul", "source": { "kind": "collection", "collectionItemId": "<ghoul collectionItemId>" } },
    { "key": "asset.altar", "source": { "kind": "generate", "generationKind": "prop",
        "prompt": "Low stone altar, cracked slab top, barnacles and green tarnish, readable from above" } }
  ],
  "entities": {
    "create": [
      { "key": "prop.brazier-north", "assetKey": "asset.brazier",
        "patch": { "name": "North Brazier", "worldPosition": [0, 0, -3],
          "light": { "enabled": true, "color": "#ff9a4d", "intensity": 1.2, "brightRangeFeet": 20, "dimRangeFeet": 40, "castShadow": true },
          "visibility": { "audience": "everyone", "selectedMemberIds": [], "gmPresentation": "normal",
            "playerMechanics": { "collision": true, "sightBlocking": false, "lighting": true } } } },
      { "key": "prop.altar", "assetKey": "asset.altar",
        "patch": { "name": "Drowned Altar", "worldPosition": [0, 0, 0], "blocksMovement": true,
          "visibility": { "audience": "everyone", "selectedMemberIds": [], "gmPresentation": "normal",
            "playerMechanics": { "collision": true, "sightBlocking": false, "lighting": false } } } },
      { "key": "monster.ghoul-a", "assetKey": "asset.ghoul",
        "patch": { "name": "Ghoul", "horizontalPosition": [2, 1], "disposition": "hostile",
          "visibility": { "audience": "everyone", "selectedMemberIds": [], "gmPresentation": "normal",
            "playerMechanics": { "collision": true, "sightBlocking": false, "lighting": false } } } }
    ]
  },
  "blockers": { "upsert": [ { "key": "blocker.north-wall", "worldStart": [-4, -5], "worldEnd": [4, -5], "elevationLevel": 0 } ] },
  "environment": { "ambientLightMode": "dark", "weatherPreset": "fog", "timeOfDayMinutes": 1320 },
  "encounter": { "mode": "manual", "entries": [
    { "key": "encounter.ghoul", "name": "Ghoul", "placementKeys": ["monster.ghoul-a"], "visibility": "everyone" } ] }
}
```

The server creates the token's own monster sheet. Do not supply a sheet id.

The `encounter` section saves a campaign encounter preset named "<label> encounter" and a draft of it in the scene. Nothing starts and players see no change. `mode` is `manual` (the DM types each score) or `numeric-roll`. An entry's `visibility` is applied to its tokens when the encounter begins: `dm` hides them from players and `everyone` reveals them, whatever the entity patch said. No tool can begin the draft; the DM does that in the app. `script-outset-encounters` has the exact steps and the live tools. A new scene with no rally point gets one automatically; move it with an `entities.update` on the marker tagged `rally-point`.

## Existing-scene merge

Read `get_scene` first. Use its `revision` and its entity, blocker and encounter ids.

```json
{
  "version": 2,
  "coordinateSpace": "world-v1",
  "target": { "kind": "existing", "campaignId": "<campaignId>", "sceneId": "<sceneId>", "baseRevision": "<revision>" },
  "entities": {
    "update": [ { "entityId": "<brazier entityId>", "patch": { "name": "Cold Brazier",
      "light": { "enabled": false, "color": "#ff9a4d", "intensity": 1.2, "brightRangeFeet": 20, "dimRangeFeet": 40 } } } ],
    "remove": ["<rubble entityId>"]
  }
}
```

- An update patch changes only the fields it names. `light` is a whole object: send all five required fields.
- Updating a monster's `horizontalPosition` stands it on the ground at the new spot. Omitting `altitude` keeps its current height above the ground.
- A build cannot create, update, move or remove characters, NPCs or portals; the server rejects it. Reference existing characters and monsters only in `encounter.entries[].existingEntityIds`.
- Name every removal to the user before apply.

## Ranges

`entities.createRanges` places a grid of one asset. The server expands it into ordinary creates with keys `<keyPrefix>.x<column>.z<row>`, and each one counts toward the 2,500 limit.

```json
{ "keyPrefix": "prop.pew", "assetKey": "asset.pew", "count": [2, 4],
  "originWorldPosition": [-2, 0, 2], "columnStep": [4, 0, 0], "rowStep": [0, 0, 1.5],
  "patch": { "visibility": { "audience": "everyone", "selectedMemberIds": [], "gmPresentation": "normal",
    "playerMechanics": { "collision": true, "sightBlocking": false, "lighting": false } } } }
```

For creatures use `originHorizontalPosition` with two-number steps instead.

## Lights

A `light` belongs to an entity. Required: `enabled`, `color` (`#rrggbb`), `intensity`, `brightRangeFeet`, `dimRangeFeet`. Optional: `anchor`, `castShadow`, `fixtureShadows`, `shadowSoftness` (0 to 4).

- `anchor` is three fractions of the fitted model's X, Y and Z extent, before the instance's scale and rotation. Omit it to use the asset's saved anchor.
- Author a source the players must light themselves with `enabled: false`.
- `brightRangeFeet` and `dimRangeFeet` are gameplay vision. `intensity` and shadows are rendering. Changing one does not change the other.

## Environment

`environment` patches only the fields you send: `ambientLightMode` (`auto`, `bright`, `dim`, `dark`), `lightingMode` (`simple`, `realistic`), `weatherPreset` (`clear`, `cloudy`, `fog`, `rain`, `storm`), `windStrength`, `moonPhase`, `timeOfDayMinutes`, `timeRunning`, `visualFill`, `diorama`, and the grid fields `gridTopology`, `gridLineSpacing`, `gridOrigin`, `feetPerGridUnit`, `elevationStepWorld`, `distanceDisplayUnit`. Weather and fog are free scene state. `visualFill` brightens dark surfaces for the eye only; it does not change what tokens can see.

## Locks on the map

A locked entity cannot be dragged on the map. Its interactions still work.

- Terrain entities created by a build are locked: uploaded 2D maps and modular pieces. Nothing to do.
- Props and creatures are created unlocked, and no tool sets the lock. Decide which should stay unlocked: anything a player or the DM picks up, opens, moves or carries during play, such as a chest, a lever, a removable relic or a door leaf. A fixed altar is locked while the relic on it stays unlocked.
- Give the DM that list. In the app the DM uses **Lock all props** for the scene, then turns off **Lock on map** on each exception.

## Scene settings and order

These are not blueprint fields. Load `contract: "sceneSettings"`, then:

```json
{ "campaignId": "<campaignId>", "sceneId": "<sceneId>",
  "settings": { "label": "Drowned Chapel", "cameraMode": "tactical", "gridVisible": true,
    "fixedEnvironment": { "timeOfDayMinutes": 1320, "weatherPreset": "fog" } } }
```

`update_scene_settings` also accepts `gridMinorColor`, `gridMajorColor`, `transparentGround`, `skyboxVisible`, `travelMap` (`enabled`, `sightRadiusSquares`) and saved arrival `audio`. `null` clears `travelMap`, `audio` or `fixedEnvironment`. Saving audio never starts playback. On a travel map, only a creature can uncover the map as it moves, so represent the party with a friendly creature token.

`update_campaign_scene_layout` replaces the scene menu order. Send `layoutRevision` from `list_campaign_scenes` and the full `items` list. A group entry without `groupId` creates a group. Scenes you leave out follow at the end, but groups you leave out are deleted, so resend every group you want to keep.

```json
{ "campaignId": "<campaignId>", "layoutRevision": "<layoutRevision>",
  "items": [ { "sceneId": "<village sceneId>" },
    { "group": { "label": "Chapel" }, "sceneIds": ["<chapel sceneId>", "<crypt sceneId>"] } ] }
```
