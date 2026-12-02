# Adventure packages

## Contents

- [What a package is](#what-a-package-is)
- [What a package can carry](#what-a-package-can-carry)
- [Keys, references and order](#keys-references-and-order)
- [Two packages: scenes, then keyed content](#two-packages-scenes-then-keyed-content)
- [Worked example: scene package](#worked-example-scene-package)
- [Worked example: content package](#worked-example-content-package)
- [Read the preview](#read-the-preview)
- [Apply and poll](#apply-and-poll)

## What a package is

An adventure package is one JSON object that describes changes across the scenes of one campaign. `preview_adventure_package` validates and stores it and returns one diff and one estimate. `apply_adventure_package` applies that stored preview in dependency order.

The server validates `package` strictly. Load the full shape first:

```json
{ "contract": "adventurePackage" }
```

Send that to `get_authoring_payload_schema`. The returned schema is the authority for every nested field.

Required top-level fields: `schemaVersion` 2, `coordinateSpace` `world-v1`, `campaignId`, `packageId` (a fresh UUID v4) and `name`. A package needs at least one item. Unknown fields are rejected.

## What a package can carry

| Field | Max | Carries | Detail in |
| --- | --- | --- | --- |
| `maps` | 25 | A map from the campaign Collection (`existingCollection`) or a ready personal map (`preparedMap`, with the `libraryItemId` from `resolve_prepared_map`) | `build-outset-scenes` |
| `sceneBuilds` | 25 | One scene blueprint each, for a new scene or an exact revision of an existing one | `build-outset-scenes` |
| `actorDefinitions`, `actorOwnerAssignments`, `actorPlacements` | 250 each | New persistent NPC or character sheets (an `actorId` you choose and a `draft`), their owners, and their tokens | `manage-outset-characters` |
| `monsterPlacements`, `monsterLinks` | 250 each | A monster token from a stat block entry (`packId`, `entryId`) with its own sheet; a link from an existing token to a campaign monster | `manage-outset-monsters` |
| `encounterPresets` | 100 | A named group of placed creatures the DM can start as an encounter | `script-outset-encounters` |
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
- Each scene build takes its own UUID `submissionId`. Each actor, monster and door placement takes its own UUID `operationId`, and placements take a new `entityId` you choose.
- Creature positions are `horizontalPosition` (world `[x, z]`) plus optional `altitude` above the ground beneath them. Everything else in a blueprint uses `worldPosition` (world `[x, y, z]`).
- Every entity a blueprint creates states its `visibility`. Hide a creature from players with the `gmOnly` audience and a `concealmentReason`.

## Two packages: scenes, then keyed content

Actor, monster, door and encounter items point at a scene by reference, so they can target a scene the same package builds. Note, trap, loot, portal and terrain items carry a literal `sceneId`, which a new scene gets only at preview. Prepare a new scene in two packages:

1. **Scene package:** `maps`, `sceneBuilds`, actors, monsters, `encounterPresets`. Preview, approve, apply to `completed`.
2. Read each new `sceneId` from the preview's `sceneBuilds[].build.sceneId` or the operation's `items[].resolvedIds`. Read entity ids and positions from `get_scene`.
3. **Content package:** `spatialNoteBatches`, `trapBatches`, `lootBatches`, portals and `rollTables`, with a new `packageId`. It costs no credits; still show its preview.

When every scene already exists, one package is enough.

## Worked example: scene package

A new scene on an owned map with an NPC, a hidden monster and an encounter.

```json
{
  "package": {
    "schemaVersion": 2,
    "coordinateSpace": "world-v1",
    "campaignId": "camp_8f2c",
    "packageId": "6f0c1e52-3b7a-4c1d-9e2f-0a1b2c3d4e5f",
    "name": "The Salt Cellars: scenes",
    "maps": [
      {"key":"map.cellar","source":{"kind":"existingCollection","collectionItemId":"col_cellar_map"}}
    ],
    "sceneBuilds": [
      {
        "key": "scene.cellar",
        "submissionId": "0b9d3c1e-5a2f-4e77-8c10-4f6a7b8c9d01",
        "blueprint": {
          "version": 2,
          "coordinateSpace": "world-v1",
          "target": {"kind":"new","campaignId":"camp_8f2c","label":"Flooded Cellar"},
          "assets": [
            {"key":"cellar-map","source":{"kind":"packageMap","mapKey":"map.cellar"}}
          ],
          "entities": {
            "create": [
              {
                "key": "floor",
                "assetKey": "cellar-map",
                "patch": {
                  "worldPosition": [0, 0, 0],
                  "visibility": {
                    "audience": "everyone",
                    "selectedMemberIds": [],
                    "gmPresentation": "normal",
                    "playerMechanics": {"collision":false,"sightBlocking":false,"lighting":false}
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
        "horizontalPosition": [2, -3]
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
        "horizontalPosition": [6, 4],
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
    ]
  }
}
```

Copy `collectionItemId` from an item's `id` in `list_scene_build_inputs`. Copy `packId` from `list_monster_compendium_entries`; `entryId` is that entry's `id`. A package with no `generate` asset source estimates 0 credits.

For a scene with no map, build its rooms from an installed terrain kit: `draft_modular_dungeon_blueprint` returns a blueprint you can use as a scene build's `blueprint` (see `build-outset-scenes`, also for map scale and grid).

## Worked example: content package

One private GM note in the scene the first package created. Every note field shown except `key` is required; leave unused text empty.

```json
{
  "package": {
    "schemaVersion": 2,
    "coordinateSpace": "world-v1",
    "campaignId": "camp_8f2c",
    "packageId": "7a1d2f63-4c8b-4d2e-8f30-1b2c3d4e5f60",
    "name": "The Salt Cellars: keyed content",
    "spatialNoteBatches": [
      {
        "key": "notes.cellar",
        "request": {
          "campaignId": "camp_8f2c",
          "sceneId": "flooded-cellar-1a2b3c4d",
          "operationId": "e4c6a8b0-3d5f-4b7c-9e1a-4f6b8c0d2e34",
          "operations": [
            {
              "kind": "upsert",
              "note": {
                "schemaVersion": 2,
                "coordinateSpace": "world-v1",
                "id": "note-cellar-1",
                "sceneId": "flooded-cellar-1a2b3c4d",
                "key": "1",
                "name": "Flooded stair",
                "anchor": {
                  "kind": "world",
                  "worldPoint": [6, 0, 4],
                  "elevationLevel": 0,
                  "worldRegion": {"kind":"circle","radius":3}
                },
                "readAloud": "Cold water laps the fourth step.",
                "handout": "",
                "secrets": "The warden rises when anyone enters the water.",
                "checks": [{"id":"spot-warden","label":"Notice the shape below","dc":13,"ability":"Wisdom (Perception)"}],
                "creatures": "1 Drowned Warden. It does not leave the water.",
                "treasure": "",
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

Creating a note never shows it to players.

## Read the preview

| Field | Meaning |
| --- | --- |
| `previewHash`, `packageId` | Pass both to apply |
| `readiness.ready` | Apply refuses while this is false |
| `readiness.diagnostics` | Each has `severity`, `code`, `message` and often a `path` into the package |
| `sceneBuilds[].build` | The child scene preview: `id`, `sceneId`, `diff`, `warnings`, `estimate` |
| `visualDiff` | One summary per item, by `key` and `domain` |
| `estimate` | `expectedCreditMicros` and `reservationCreditMicros` for the whole package |

To show the DM a picture of a scene, call `get_scene_build_preview_artifact` with that build's `id`. Never apply child scene builds yourself; the package applies them. Previewing the identical package again returns the stored preview.

## Apply and poll

```json
{
  "campaignId": "camp_8f2c",
  "packageId": "6f0c1e52-3b7a-4c1d-9e2f-0a1b2c3d4e5f",
  "previewHash": "9c1f4e2a7b3d5f60819a2b4c6d8e0f1a3b5c7d9e1f20426486a8cae0b2d4f617",
  "maxEstimatedCreditMicros": 0
}
```

`maxEstimatedCreditMicros` is the ceiling the DM approved, at least `estimate.reservationCreditMicros`. Use 0 when nothing is generated.

The operation has `status`, `items` (each with `key`, `domain`, `status`, `resolvedIds`, `error`) and `sceneBuilds` (each with `key`, `buildId`, `status`).

| Operation `status` | Do |
| --- | --- |
| `pending` | A scene build or placement is still running. Poll `get_scene_build_summary` with each `buildId`. When they finish, call `apply_adventure_package` again with the same arguments; it skips completed items |
| `completed` | Terminal. Read `resolvedIds` for the new ids |
| `failed` | The apply call returned an error. Read `error` and the failed item with `get_adventure_package_operation`. Earlier items stay applied. Fix the cause, then call apply again with the same arguments |

A scene build that finishes with failed generation items stops the package. Retry those items with `retry_scene_build_items` (see `build-outset-scenes`), then call apply again. If an existing scene changed after the preview, its build is refused and the package fails. Build a new package, with a new `packageId` and `submissionId`, against the scene's current `revision`, holding only the items not yet completed.
