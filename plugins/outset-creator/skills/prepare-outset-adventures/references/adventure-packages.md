# Adventure packages

## Contents

- [What a package is](#what-a-package-is)
- [What a package can carry](#what-a-package-can-carry)
- [Keys, references and order](#keys-references-and-order)
- [One package: a scene and its keyed content](#one-package-a-scene-and-its-keyed-content)
- [Worked example](#worked-example)

## What a package is

An adventure package is one JSON object that describes changes across the scenes of one campaign. `preview_adventure_package` validates and stores it and returns one diff and one estimate. `apply_adventure_package` applies that stored preview in dependency order.

The server validates `package` strictly. Load the full shape first:

```json
{ "contract": "adventurePackage" }
```

Send that to `get_authoring_payload_schema`.

Required top-level fields: `schemaVersion` 2, `coordinateSpace` `world-v1`, `campaignId`, `packageId` (a fresh UUID v4) and `name`. A package needs at least one item. Unknown fields are rejected.

## What a package can carry

| Field | Max | Carries | Detail in |
| --- | --- | --- | --- |
| `maps` | 25 | A map from the campaign Collection (`existingCollection`) or a ready personal map (`preparedMap`, with the `libraryItemId` from `resolve_prepared_map`) | `build-outset-scenes` |
| `sceneBuilds` | 25 | One scene blueprint each, for a new scene or an exact revision of an existing one | `build-outset-scenes` |
| `actorDefinitions`, `actorOwnerAssignments`, `actorPlacements` | 250 each | New persistent NPC or character sheets (an `actorId` you choose and a `draft`), their owners, and their tokens | `manage-outset-characters` |
| `monsterPlacements`, `monsterLinks` | 250 each | A monster token from a stat block entry (`packId`, `entryId`) with its own sheet; a link from an existing token to a campaign monster | `manage-outset-monsters` |
| `encounterPresets` | 100 | An encounter preset and its draft in the scene. Nothing starts | `script-outset-encounters` |
| `rollTables`, `encounterScripts`, `macros`, `sfxCues` | 250, 100, 250, 250 | Random tables, phased encounters, sheet macros, sound cues | `script-outset-encounters` |
| `spatialNoteBatches` | 25 | Private GM notes pinned to the map: read-aloud, secrets, checks, treasure, links | `add-outset-traps-loot-and-doors` |
| `trapBatches`, `lootBatches` | 25 each | Traps and loot containers | `add-outset-traps-loot-and-doors` |
| `rasterDoors`, `portalEndpoints`, `portalLinks`, `terrainUpdates` | 250, 250, one, 250 | Doors cut into a map's walls, scene-to-scene portals, terrain interactions | `add-outset-traps-loot-and-doors` |
| `dependencies` | 1,000 | Extra ordering edges between item keys | this page |

A package does not carry adventure documents, briefings or campaign trackers.

`monsterPlacements` take no model. To give a creature an owned or generated model, create it inside the scene blueprint instead.

## Keys, references and order

- Every item has a `key` (letters, digits, `.`, `_`, `-`; up to 80 characters), unique in the package.
- Items point at each other by key:

| To point at | Use |
| --- | --- |
| A scene built in this package | `{ "kind": "sceneBuild", "sceneBuildKey": "..." }` |
| A scene that already exists | `{ "kind": "existingScene", "sceneId": "..." }` |
| An entity a blueprint creates | `{ "kind": "sceneBuildPlacement", "sceneBuildKey": "...", "placementKey": "..." }` |
| A monster this package places | `{ "kind": "monsterPlacement", "placementKey": "..." }` |
| An entity already in a scene | `{ "kind": "existingEntity", "scene": { ... }, "entityId": "..." }` |
| An actor defined in this package | `{ "kind": "actorDefinition", "actorDefinitionKey": "..." }` |
| A package map, from a blueprint asset | `{ "kind": "packageMap", "mapKey": "..." }` |

- The server orders items from these references: maps, then scene builds, then everything that names them. Add `dependencies` only for an order the references do not imply. A scene build can depend only on maps and other scene builds.
- No reference kind names an actor token this package places. To put one in an encounter, use `existingEntity` with the same `scene` and the placement's `entityId`, and add `{ "key": "<preset key>", "dependsOn": ["<actor placement key>"] }` to `dependencies`.
- Each scene build takes its own UUID v4 `submissionId`. Each actor, monster and door placement takes its own UUID v4 `operationId`, and placements take a new `entityId` you choose.
- Creature positions are `horizontalPosition` (world `[x, z]`) plus optional `altitude` above the ground beneath them. Everything else in a blueprint uses `worldPosition` (world `[x, y, z]`).
- Every entity a blueprint creates states its `visibility`. An encounter entry's `visibility` is applied to its tokens when the encounter begins: `dm` hides them, `everyone` reveals them.

## One package: a scene and its keyed content

Every item names its scene by reference, so one package can build a scene and fill it.

- `spatialNoteBatches`, `trapBatches`, `lootBatches` and `portalEndpoints` take a `scene` beside `key`. Each `source` and `target` of a `portalLinks` link takes a `scene` beside `entityId`. Use `existingScene` for a scene that exists and `sceneBuild` for one this package builds.
- The batch `request` and the records inside it (`note`, `declaration`, `container`, the endpoint `draft`) carry no `sceneId`. The server refuses one, for existing scenes too. The sibling skills show these records for their own tools, where each carries `sceneId` and a loot container carries `entityId`; in a package leave both out.
- A loot `container` names its holder with `entity`, one of the entity references above, in the batch's scene. `sceneBuildPlacement` puts loot in a prop the blueprint creates.
- A `sceneBuildKey` that names no scene build in the package fails preview with a message naming the item.

These still take literal ids. Add them once the scene exists, with the sibling skills or a later package:

- `terrainUpdates`.
- A trap with an `attachment` to a host entity, in a scene this package creates. Preview refuses it; a region trap works.
- A note's entity anchor, a loot container's `access.interaction` target, trap geometry that names an entity, and teleport destinations.

A literal id is known early only for an entity whose id you choose: a token this package places, or a portal endpoint. A prop the blueprint creates gets its id at apply; read it with `get_scene` afterwards. A package carries no object interactions, so a lock is always added after apply. For a locked chest, put its loot in the package with `access: {"kind":"unrestricted"}` only if players cannot reach the scene before you add the lock; otherwise add the loot together with the lock (see `add-outset-traps-loot-and-doors`).

A portal to an existing scene takes one `portalEndpoints` item per end, the existing end with `existingScene` and a `worldPosition` read from `get_scene`, and one `portalLinks` entry naming both `entityId` values. Both ends need the same `visibility` audience. The link is applied after both endpoints without `dependencies`.

## Worked example

A new scene on an owned map with an NPC, a hidden monster, an encounter, a chest of loot and a private GM note. Every note field shown except `key` is required; leave unused text empty.

```json
{
  "package": {
    "schemaVersion": 2,
    "coordinateSpace": "world-v1",
    "campaignId": "<campaignId>",
    "packageId": "6f0c1e52-3b7a-4c1d-9e2f-0a1b2c3d4e5f",
    "name": "The Salt Cellars",
    "maps": [{"key":"map.cellar","source":{"kind":"existingCollection","collectionItemId":"<map collectionItemId>"}}],
    "sceneBuilds": [
      {
        "key": "scene.cellar",
        "submissionId": "0b9d3c1e-5a2f-4e77-8c10-4f6a7b8c9d01",
        "blueprint": {
          "version": 2,
          "coordinateSpace": "world-v1",
          "target": {"kind":"new","campaignId":"<campaignId>","label":"Flooded Cellar"},
          "assets": [
            {"key":"cellar-map","source":{"kind":"packageMap","mapKey":"map.cellar"}},
            {"key":"chest-model","source":{"kind":"collection","collectionItemId":"<chest collectionItemId>"}}
          ],
          "entities": {
            "create": [
              {
                "key": "floor",
                "assetKey": "cellar-map",
                "patch": {
                  "worldPosition": [0,0,0],
                  "visibility": {
                    "audience": "everyone",
                    "selectedMemberIds": [],
                    "gmPresentation": "normal",
                    "playerMechanics": {"collision":false,"sightBlocking":false,"lighting":false}
                  }
                }
              },
              {
                "key": "chest",
                "assetKey": "chest-model",
                "patch": {
                  "worldPosition": [8,0,5],
                  "visibility": {
                    "audience": "everyone",
                    "selectedMemberIds": [],
                    "gmPresentation": "normal",
                    "playerMechanics": {"collision":true,"sightBlocking":false,"lighting":false}
                  }
                }
              }
            ]
          }
        }
      }
    ],
    "actorDefinitions": [
      {
        "key": "npc.maren",
        "actorId": "npc-maren-holt",
        "draft": {
          "kind": "npc",
          "name": "Maren Holt",
          "compendiumSource": {"packId":"<packId>","entryId":"<entryId of the closest stat block>"}
        }
      }
    ],
    "actorPlacements": [
      {
        "key": "place.maren",
        "actor": {"kind":"actorDefinition","actorDefinitionKey":"npc.maren"},
        "scene": {"kind":"sceneBuild","sceneBuildKey":"scene.cellar"},
        "entityId": "token-maren-holt",
        "operationId": "c2a4e6f8-1b3d-4f5a-9c7e-2d4f6a8b0c12",
        "horizontalPosition": [2,-3]
      }
    ],
    "monsterPlacements": [
      {
        "key": "mon.warden",
        "scene": {"kind":"sceneBuild","sceneBuildKey":"scene.cellar"},
        "operationId": "d3b5f7a9-2c4e-4a6b-8d0f-3e5a7b9c1d23",
        "entityId": "token-drowned-warden",
        "packId": "<packId>",
        "entryId": "<entryId>",
        "horizontalPosition": [6,4],
        "name": "Drowned Warden",
        "visibility": {
          "audience": "gmOnly",
          "selectedMemberIds": [],
          "concealmentReason": "secret",
          "gmPresentation": "ghosted",
          "playerMechanics": {"collision":false,"sightBlocking":false,"lighting":false}
        }
      }
    ],
    "encounterPresets": [
      {
        "key": "enc.cellar",
        "scene": {"kind":"sceneBuild","sceneBuildKey":"scene.cellar"},
        "presetId": "enc-cellar-ambush",
        "name": "Cellar ambush",
        "mode": "numeric-roll",
        "entries": [
          {
            "id": "warden",
            "name": "Drowned Warden",
            "entities": [{"kind":"monsterPlacement","placementKey":"mon.warden"}],
            "visibility": "dm"
          }
        ]
      }
    ],
    "lootBatches": [
      {
        "key": "loot.cellar",
        "scene": {"kind":"sceneBuild","sceneBuildKey":"scene.cellar"},
        "request": {
          "campaignId": "<campaignId>",
          "operationId": "f5d7b9c1-4e6a-4c8d-8f2b-5a7c9d1e3f45",
          "operations": [
            {
              "kind": "upsert",
              "container": {
                "schemaVersion": 1,
                "id": "loot-cellar-chest",
                "name": "Salt-crusted chest",
                "entity": {"kind":"sceneBuildPlacement","sceneBuildKey":"scene.cellar","placementKey":"chest"},
                "access": {"kind":"unrestricted"},
                "entries": [{"id":"gold","kind":"currency","quantity":40,"provenance":{"sourceKind":"mcp"},"currency":{"denominationId":"gp"}}]
              }
            }
          ]
        }
      }
    ],
    "spatialNoteBatches": [
      {
        "key": "notes.cellar",
        "scene": {"kind":"sceneBuild","sceneBuildKey":"scene.cellar"},
        "request": {
          "campaignId": "<campaignId>",
          "operationId": "e4c6a8b0-3d5f-4b7c-9e1a-4f6b8c0d2e34",
          "operations": [
            {
              "kind": "upsert",
              "note": {
                "schemaVersion": 2,
                "coordinateSpace": "world-v1",
                "id": "note-cellar-1",
                "key": "1",
                "name": "Flooded stair",
                "anchor": {"kind":"world","worldPoint":[6,0,4],"elevationLevel":0,"worldRegion":{"kind":"circle","radius":3}},
                "readAloud": "Cold water laps the fourth step.",
                "handout": "",
                "secrets": "The warden rises when anyone enters the water.",
                "checks": [{"id":"spot-warden","label":"Notice the shape below","dc":13,"ability":"Wisdom (Perception)"}],
                "creatures": "1 Drowned Warden. It does not leave the water.",
                "treasure": "40 gp in the chest.",
                "developments": "",
                "tags": ["cellar"],
                "links": {"entityIds":["token-drowned-warden"],"encounterIds":["enc-cellar-ambush"],"assetIds":[]},
                "status": "prepared",
                "provenance": {"sourceKind":"mcp","sourceLabel":"The Salt Cellars, area 1"}
              }
            }
          ]
        }
      }
    ]
  }
}
```

Copy `collectionItemId` from an item's `id` in `list_scene_build_inputs`. Find a stat block with `list_monster_compendium_entries` and `query` set to part of its name; copy its `packId`, and its `id` as `entryId`. A package with no `generate` asset source estimates 0 credits.

For a scene with no map, build its rooms from an installed terrain kit: `draft_modular_dungeon_blueprint` returns a blueprint you can use as a scene build's `blueprint` (see `build-outset-scenes`, also for map scale and grid).

Next, read [preview and apply](preview-and-apply.md) to read the preview, apply it and resume a pending apply.
