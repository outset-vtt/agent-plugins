# Traps and hazards

## Contents

- How traps work
- Tools
- Declaration fields
- Worked example
- Trap on an object
- Running a trap at the table
- Failures

## How traps work

A trap is a private declaration plus two independent states:

- `discoveryState`: `hidden` or `revealed`.
- `mechanicalState`: `armed`, `triggered` or `disabled`.

Authoring never changes either state. New traps start `hidden` and `armed`; updates keep the current states.

Outset never applies trap consequences. A trigger freezes the targets, the save and the effects, sends saving throw requests to players, and waits for the DM, who applies damage, conditions and movement by hand and then marks the resolution complete. Tell the user this whenever you author effects.

An armed trap also springs during play when a creature's movement enters or crosses its region, or at a turn start, according to `trigger.event`. Movement pauses at the boundary until the DM decides.

Players see nothing of a hidden trap. For a revealed trap they see a hazard marker, and the name, mechanics and results only as `disclosure` allows. A player whose creature is next to the marker can roll the disarm check from it.

## Tools

| Tool | Use |
| --- | --- |
| `discover_trap_rule_capabilities` | Returns `checks`, `saves`, `damageTypes` and `conditions` for the campaign's rules. Use only these ids. See the note below the table. |
| `list_traps` | All traps in a campaign, or one scene with `sceneId`. |
| `get_trap` | One trap with its integer `revision`, states and `lastResolution`. |
| `preview_trap_batch` | Stores a batch under `operationId` and returns `baseRevision`, `previewHash`, `changes` and `unchangedTrapIds`. Changes nothing. |
| `apply_trap_batch` | Applies the stored preview. Send `campaignId`, `operationId`, `baseRevision`, `previewHash` only. |
| `change_trap_state` | Reveal, hide, arm or disable; or set `completeResolution: true`. |
| `resolve_trap_check` | Roll the declared detection or disarm check for one creature. |
| `trigger_trap` | Spring an armed trap. |
| `reset_trap` | Return a triggered trap to armed. |

`checks` and `saves` are one long list of every numeric sheet value. In the SRD 5.2.1 rules use the bare skill id for a check (`perception`, `investigation`, `sleightOfHand`) and the ability plus `Save` for a save (`dexteritySave`, `constitutionSave`). Use the lowercase damage types (`piercing`, `poison`) and condition ids (`poisoned`, `prone`).

## Declaration fields

Each `upsert` operation carries a full `declaration`. An update replaces the whole declaration, so start from `get_trap` and resend every field you want to keep.

| Field | Notes |
| --- | --- |
| `schemaVersion`, `coordinateSpace` | Always `2` and `world-v1`. |
| `id`, `sceneId`, `name` | You choose `id`. Reuse it to update. `sceneId` must equal the batch `sceneId`. |
| `trigger.event` | `enter`, `cross`, `interact`, `turn_start` or `manual`. An `interact` trap must have an `attachment`; see Trap on an object. |
| `trigger.worldRegion` | `circle` (`center` `[x, z]`, `radius`), `rectangle` (`x`, `z` are the minimum corner; `width`, `depth`) or `polygon` (`points`). Optional `elevationLevel`. |
| `targets.selector` | `all`, `creatures`, `characters`, `npcs`, `monsters` or `tags` (with `tags`). |
| `targets.mode` | `triggering_creature` hits only the creature that set it off. `area` hits everything in `affectedRegion`, or in the trigger region when that is omitted. |
| `save` | Optional `{ semantic, dc }` with a value from `saves`. Without a save, the failure effects apply to every target. |
| `failureEffects`, `successEffects` | Arrays of `damage` (`formula`, `damageType`, optional `multiplier` such as `0.5` for half), `condition` (`condition`, optional `duration` as `{ value, unit }` with unit `round`, `turn`, `minute`, `hour`, `day` or `permanent`), `movement` (`destination` as `{ kind: "relative", worldOffset: [x, z] }` or `{ kind: "absolute", worldPosition: [x, z] }`, plus `arrival`) or `teleport` (`destination` with `sceneId` and `worldPosition`, plus `arrival`). `arrival` is `exact` or `nearestOpen`. At most one `movement` or `teleport` per branch. Both arrays are required; use `[]` for none. |
| `detection`, `disarm` | Optional `{ semantic, dc }` with a value from `checks`. Add `failureBehavior: "trigger"` to `disarm` to spring the trap on a failed attempt. |
| `passiveDetection.rangeFeet` | Needs `detection`. A player creature within range whose passive score (10 plus its check modifier) meets the DC notices the trap. Only that creature's players see it; the trap stays `hidden` for everyone else. |
| `reset` | `manual`, `timed` (`delaySeconds`), `rounds` (`rounds`) or `event` (`encounter_end`, `short_rest`, `long_rest`, `scene_load`). |
| `disclosure` | `name`: `gm_only`, `when_revealed` or `always`. `mechanics`: `gm_only` or `when_revealed`. `results`: `gm_only` or `public`. |
| `revealOnTrigger` | Triggering reveals the trap unless this is `false`. |
| `geometry` | Required. `{}` is valid. Optional `hidden`, `revealed`, `triggered`, `disabled` arrays of `{ kind: "entity" | "asset" | "collection", id }` name what to draw in each state. `hidden` cannot use `entity`. |
| `attachment` | Optional host: `target` (a `prop`, `creature`, `rasterDoor` or `modularTerrain` in the same scene) and `anchor`, the host's world pose when you author. See Trap on an object. |
| `spatialGmNoteId` | Optional id of the keyed GM note this trap belongs to. |
| `tags`, `provenance` | Both required. Use `tags: []` and `provenance: { "sourceKind": "mcp" }`. |
| `gmBoundaryColor` | Optional six-digit hex such as `#c2410c` for the DM's outline. |

## Worked example

A dart trap on a 10 by 5 strip, hitting the creature that enters it.

1. `discover_trap_rule_capabilities` and confirm `dexteritySave`, `perception`, `sleightOfHand`, `piercing` and `poison` are listed (they are in the SRD 5.2.1 rules).
2. `preview_trap_batch`:

```json
{
  "campaignId": "<campaignId>",
  "sceneId": "<crypt sceneId>",
  "operationId": "5f0c2a8e-3b1d-4c7a-9e21-6a4d0b8f1c33",
  "operations": [
    {
      "kind": "upsert",
      "declaration": {
        "schemaVersion": 2,
        "coordinateSpace": "world-v1",
        "id": "trap-crypt-darts",
        "sceneId": "<crypt sceneId>",
        "name": "Poison darts",
        "trigger": {
          "event": "enter",
          "worldRegion": { "kind": "rectangle", "x": 10, "z": -5, "width": 10, "depth": 5 }
        },
        "targets": { "selector": "creatures", "mode": "triggering_creature" },
        "save": { "semantic": "dexteritySave", "dc": 13 },
        "failureEffects": [
          { "kind": "damage", "formula": "1d4", "damageType": "piercing" },
          { "kind": "damage", "formula": "2d6", "damageType": "poison" }
        ],
        "successEffects": [],
        "detection": { "semantic": "perception", "dc": 15 },
        "passiveDetection": { "rangeFeet": 10 },
        "disarm": { "semantic": "sleightOfHand", "dc": 15, "failureBehavior": "trigger" },
        "reset": { "kind": "manual" },
        "geometry": {},
        "disclosure": { "name": "when_revealed", "mechanics": "gm_only", "results": "public" },
        "tags": [],
        "provenance": { "sourceKind": "mcp" }
      }
    }
  ]
}
```

3. Show the user the returned `changes` (one `create`). After approval, `apply_trap_batch`:

```json
{
  "campaignId": "<campaignId>",
  "operationId": "5f0c2a8e-3b1d-4c7a-9e21-6a4d0b8f1c33",
  "baseRevision": "<baseRevision from the preview>",
  "previewHash": "<previewHash from the preview>"
}
```

4. `get_trap` with `trapId: "trap-crypt-darts"`. Expect `discoveryState: "hidden"`, `mechanicalState: "armed"`.

To remove a trap, send `{ "kind": "remove", "trapId": "...", "expectedRevision": <revision> }` in a batch. To update, send the full declaration with `expectedRevision`.

## Trap on an object

For a needle in a lock or a trapped lid, attach the trap to the object and use `trigger.event: "interact"`. Change these fields of the example:

```text
"trigger": { "event": "interact", "worldRegion": { "kind": "circle", "center": [14, -3], "radius": 2.5 } },
"attachment": {
  "target": { "kind": "prop", "entityId": "prop-sarcophagus" },
  "anchor": { "position": [14, -3], "yaw": 0, "elevationLevel": 0 }
}
```

- `anchor` records where the host stands now. For a prop or creature from `get_scene`: `position` is `[position[0], position[2]]`, `yaw` is minus `rotation[1]`, and `elevationLevel` is the entity's level (0 when absent). The regions stay world coordinates and follow the host when it moves or turns.
- `worldRegion` stays required. Put it on the object.
- The trap springs when a creature completes any action on the object, with that creature as the triggering creature. The host therefore needs a saved interaction with at least one action, such as "Open the lid" (see [interactions](interactions.md)). Without one, only `trigger_trap` springs it.


## Running a trap at the table

Use these only when the DM asks during play. Each takes a new UUID `operationId` and the trap's `expectedRevision` from `get_trap`.

1. Spot it: `resolve_trap_check` with `kind: "detection"` and the `entityId` of a creature linked to a character or monster sheet. Success sets `revealed` for the whole table. Or reveal directly with `change_trap_state` and `discoveryState: "revealed"`.
2. Disarm it: `resolve_trap_check` with `kind: "disarm"`. Success sets `disabled`. Failure springs the trap when the declaration says so.
3. Spring it: `trigger_trap`. Pass `triggeringEntityId` when `targets.mode` is `triggering_creature`. `event` defaults to `manual`; any other value must equal the declared `trigger.event`.
4. Read `lastResolution` on the returned trap: the targets, which saves went to players, and which need a DM roll or ruling.
5. After the DM has applied damage and conditions on the sheets, call `change_trap_state` with `completeResolution: true`. This also ends outstanding save requests.
6. `reset_trap` returns a triggered trap with a completed resolution to `armed`. Other reset kinds do this without a call.

Triggering and completing a resolution each post a line to table chat, limited by `disclosure`.

## Failures

| Message | Cause and fix |
| --- | --- |
| "Only an armed trap without a pending resolution can be triggered." | Complete the pending resolution or arm the trap, reload, retry. |
| "Complete the trap resolution before rearming it." or "before removing its declaration." | Call `change_trap_state` with `completeResolution: true` first. |
| "Only a triggered trap can be reset." | For a disabled trap use `change_trap_state` with `mechanicalState: "armed"`. |
| "The selected token is not linked to a rules actor." | The creature has no sheet. The DM rules by hand. |
| "Trap attachment host is missing or unsupported." | The `attachment.target` does not exist in this scene. Re-read `get_scene` or `list_entity_interactions`. |
| "Attach the trap to an object so it goes off when a creature interacts with it." | An `interact` trap has no `attachment`. |
