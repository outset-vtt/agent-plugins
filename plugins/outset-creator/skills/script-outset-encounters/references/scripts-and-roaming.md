# Encounter scripts and roaming actors

## Contents

- [Encounter scripts](#encounter-scripts)
- [Roaming actors](#roaming-actors)

## Encounter scripts

An encounter script is a private phase chart for one scene: named phases, the phases each one can lead to, and the things the DM should do when a phase starts. A script is a checklist with memory. A transition records the new phase and returns that phase's hooks. It does not roll tables, add reinforcements, create or start an encounter, or show players anything. Act on the hooks with the other tools, or tell the DM what they are.

`create_encounter_script` fields:

| Field | Meaning |
| --- | --- |
| `id`, `sceneId`, `name` | Stable id, the scene (must not be archived) and the display name |
| `initialPhaseId` | Must be one of the phase ids |
| `phases[]` | 1 to 100 phases with unique ids |
| `phases[].nextPhaseIds` | The only phases this one may transition to. Empty for a final phase |
| `phases[].encounterPresetId` | Optional preset for this phase. Must exist |
| `phases[].hooks.reactionTableId`, `moraleTableId`, `surpriseTableId` | Optional roll tables. Each must exist |
| `phases[].hooks.reinforcements[]` | `encounterPreset` (`presetId`, `targetSceneId`) or `creaturePlacement` (`actorSheetId`, `sceneId`, `entityId`, `worldPosition`). References must exist |
| `phases[].hooks.namedEventIds[]` | Free-form labels returned with the hooks. Nothing executes them |

`reinforcements` and `namedEventIds` are required arrays; send `[]` when empty. Positions are absolute `world-v1` coordinates `[x, y, z]`.

```json
{
  "campaignId": "<campaignId>",
  "id": "ambush-script",
  "sceneId": "<sceneId>",
  "name": "Goblin ambush phases",
  "initialPhaseId": "ambush",
  "phases": [
    {
      "id": "ambush",
      "name": "Ambush",
      "encounterPresetId": "goblin-ambush",
      "nextPhaseIds": ["reinforcements", "rout"],
      "hooks": { "surpriseTableId": "ambush-surprise", "reinforcements": [], "namedEventIds": [] }
    },
    {
      "id": "reinforcements",
      "name": "Wolf riders arrive",
      "nextPhaseIds": ["rout"],
      "hooks": {
        "reinforcements": [
          { "kind": "encounterPreset", "presetId": "wolf-riders", "targetSceneId": "<sceneId>" }
        ],
        "namedEventIds": ["horn-sounds"]
      }
    },
    {
      "id": "rout",
      "name": "Goblins flee",
      "nextPhaseIds": [],
      "hooks": { "moraleTableId": "goblin-morale", "reinforcements": [], "namedEventIds": [] }
    }
  ]
}
```

Creating the same id with identical content returns the existing script; different content fails with "Encounter script ID already exists." `update_encounter_script` takes `scriptId`, the exact `expectedRevision` and a full `script` object without `id`. `remove_encounter_script` also deletes the script's phase state.

`transition_encounter_script` moves the script:

```json
{
  "campaignId": "<campaignId>",
  "scriptId": "ambush-script",
  "operationId": "5a1f0c3e-8b27-4d94-a6e1-0c9b7f2d3e48",
  "expectedScriptRevision": 1,
  "expectedStateRevision": 0
}
```

- The first transition uses `expectedStateRevision: 0` and enters `initialPhaseId`. Omit `toPhaseId` or set it to the initial phase.
- Later transitions send `toPhaseId`, which must be in the current phase's `nextPhaseIds`, and the `stateRevision` from the previous receipt. No read tool returns the state revision, so record it in your report each time.
- The receipt has `fromPhaseId`, `toPhaseId`, `stateRevision` and the entered phase's `hooks`.
- "Encounter script phase transition is not allowed." means the target is not a next phase of the current one, or the script is already started and you sent no `toPhaseId`.

## Roaming actors

A roaming actor is a persistent character or NPC with a private record of where it is and how it feels about the party. `list_roaming_actors` returns every record: `actorSheetId`, `sceneId`, `entityId`, `worldPosition`, `locationName`, `attitude`, `actorRevision` and `revision`.

`update_roaming_actor` does two things in one call: it places the actor's token (or moves it if it is already placed, including from another scene) and saves the private `locationName` and `attitude`. The token move is visible to players who can see that token. The location name and attitude are private to DMs.

```json
{
  "campaignId": "<campaignId>",
  "actorSheetId": "<Vessa actorSheetId>",
  "sceneId": "<sceneId>",
  "entityId": "token-vessa",
  "operationId": "9d3b6e1a-4c70-4f25-b1d8-6a5e0f7c2b93",
  "expectedActorRevision": "4b1f0e9c7a6d5c3b2a1908f7e6d5c4b3a2910f8e7d6c5b4a39281f0e9d8c7b6a",
  "expectedStateRevision": 0,
  "worldPosition": [12.5, 0, -7.5],
  "locationName": "Market square, east stalls",
  "attitude": "Friendly. Owes the party a favor after the caravan job."
}
```

- `expectedActorRevision` is the 64-character `actorRevision` from `get_actor`. Read it immediately before the call.
- `expectedStateRevision` is `0` for an actor with no roaming record, otherwise the record's `revision` from `list_roaming_actors`.
- `entityId` is the token id. Use the actor's current one (`sheet.token.placement.entityId` from `get_actor`) to move it within its scene. Choose a new id for a first placement or a move to another scene.
- The scene must not be archived. `worldPosition` is `world-v1`; the token stands on the ground at that `[x, z]`. A token that is already placed and finds the spot blocked lands on the nearest open space within 6 grid spaces.
- Both `locationName` and `attitude` are required on every call. Resend the current values to change only the position.
- The receipt contains the new `state`. A placement that cannot complete fails with the placement error and saves no roaming record.
- "Actor revision is stale." or "Roaming state revision is stale." means re-read `get_actor` and `list_roaming_actors`, then resend with a new `operationId`.
