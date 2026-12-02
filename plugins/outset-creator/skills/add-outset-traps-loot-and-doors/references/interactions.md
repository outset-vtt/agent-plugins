# Entity interactions

## Contents

- What an interaction is
- Tools
- Targets
- Definition fields
- Authoring procedure
- Worked example
- Testing the player view
- Changing live state
- Failures

## What an interaction is

An interaction is a private behavior definition on one object: a prop, a creature, a raster door, or one door-like part of a modular terrain entity. It gives the object named states (such as `closed` and `open`), a lock, and a list of actions players can choose from the object's menu.

An action can require a state, an unlocked object, an item capability such as a key, or a check. When it succeeds it can set states and locks on this or other objects, operate a trap, retarget a portal, or show and hide a prop or terrain piece. Nothing fires by itself, and one action's effects do not set off another action.

Players receive the object's `name`, `description` and available actions, and only once the object is discovered. Conditions, check DCs, linked objects and effects stay private. Saving a definition runs nothing.

## Tools

| Tool | Use |
| --- | --- |
| `list_entity_interactions` | Every possible host in a scene: `objects` with `target`, `name`, `configured`, `state`, `locked`, `revision`, `states`. Page with `offset` while `nextOffset` is returned. |
| `get_entity_interaction` | One host's full `definition`, `state`, `locked`, `configured` and `revision`, plus the campaign's actors, members, linkable targets, installed checks and key capabilities. |
| `get_authoring_payload_schema` | Strict schemas. Contracts: `interactionDefinition`, `interactionBatch`, `interactionPreviewDraft`. |
| `preview_entity_interactions` | Validates up to 50 definitions together. Returns `changes` and `previewHash`. Applies nothing. |
| `save_entity_interactions` | Saves the previewed batch. |
| `preview_entity_interaction` | Shows what one real creature would see and what an action would do. |
| `set_entity_interaction_state` | DM override of live state, lock or discovery. |

## Targets

A target is one of:

```text
{ "kind": "prop", "entityId": "<chest entityId>" }
{ "kind": "creature", "entityId": "<warden entityId>" }
{ "kind": "rasterDoor", "doorId": "<door id>" }
{ "kind": "modularTerrain", "entityId": "<gatehouse entityId>", "interactionId": "portcullis" }
```

Copy targets from `list_entity_interactions`. Inside a condition or effect, add `sceneId` to a target to reach an object in another scene of the campaign.

## Definition fields

| Field | Notes |
| --- | --- |
| `name`, `description` | Shown to players. No secrets. `description` may be empty. |
| `states` | 2 to 12 state names. Doors must use `open` and `closed`. |
| `initialState` | Applied when a prop or creature is first configured. Later edits keep the current state. |
| `blocking` | `movement` and `vision`: the states in which the object blocks each. Use `[]` for neither. A creature cannot block. |
| `contents` | Optional `{ states, rangeFeet }`: the states in which bound loot is reachable, and the reach in feet. Needed for any loot container whose `access` points at this object. |
| `discovery` | `{ secret, revealedTo }`. `secret: false` shows the object's menu to anyone who can see it. `secret: true` hides it from every player not listed in `revealedTo`, which is `everyone` or an array of member ids. |
| `actions` | Up to 20, in menu order. |

Each action:

| Field | Notes |
| --- | --- |
| `id`, `label` | `id` is stable; `label` is the menu text. |
| `players` | `false` offers the action to the DM only. |
| `availableIn` | Optional list of states in which the action is offered, so "Close" does not show on a closed chest. |
| `rangeFeet` | Reach from the acting creature to the object. |
| `side` | `either`, `front` or `back`. Use `either` except for one-way doors. |
| `unavailable` | `disable` shows the action greyed out with a reason; `hide` removes it. Use `hide` for secret ways in. |
| `conditions` | All must hold. `{ "kind": "unlocked" }`; `{ "kind": "state", "state": "...", "target": ... }` (omit `target` for this object); `{ "kind": "inventory", "requirement": { "capabilityId": "...", "sources": ["character", "party"] } }`; `{ "kind": "tracker", "moduleId": "...", "computedId": "..." }` for a campaign tracker value. |
| `resolution` | `{ "kind": "direct" }` happens at once. `{ "kind": "askDm" }` sends the DM a request to allow or decline. `{ "kind": "check", "check": { "semantic": "...", "dc": 15 } }` asks the player to roll; use a check listed by `get_entity_interaction`. |
| `effects` | Up to 8. State effect: `{ "target": ..., "state": "...", "locked": false }` with any of the three fields; omit `target` for this object. Trap: `{ "kind": "trap", "trapId": "...", "operation": "arm" | "disable" | "trigger" }`. Portal: `{ "kind": "portal", "source": { "entityId": "..." }, "destination": { "entityId": "..." } }`. Visibility: `{ "kind": "visibility", "entity": { "entityId": "..." }, "visible": true }` for props and terrain. |

Offer several actions for alternative ways in (use the key, or pick the lock with a check). A trap attached to the object with trigger event `interact` springs after any completed action; do not add a trap effect for it.

## Authoring procedure

1. `list_entity_interactions` for the scene. Then `get_entity_interaction` for each host you will edit. Keep each `revision` and note `configured`.
2. `get_authoring_payload_schema` with `contract: "interactionBatch"`.
3. Build `payload.items`. Each item has `target`, `expectedRevision`, `definition`, and optional `state` and `locked`.
   - `expectedRevision` is the revision you read. Use `null` only for a host whose `configured` is `false`.
   - Omit `state` and `locked` to keep the live values. Setting them is a declaration: no action runs and no loot is revealed.
   - Put every object that refers to another into the same batch so links validate together.
4. `preview_entity_interactions`. Show the user the before and after for each object.
5. `save_entity_interactions` with a new UUID v4 `operationId`, the `previewHash`, and the identical `payload`. After an uncertain response, retry the identical request.
6. `get_entity_interaction` again for the new revisions.

## Worked example

A locked chest. The key unlocks it and is kept. Opening it makes its loot reachable.

```json
{
  "campaignId": "<campaignId>",
  "sceneId": "<crypt sceneId>",
  "payload": {
    "items": [
      {
        "target": { "kind": "prop", "entityId": "<chest entityId>" },
        "expectedRevision": null,
        "locked": true,
        "definition": {
          "name": "Iron-bound chest",
          "description": "A heavy chest with a tarnished lock.",
          "states": ["closed", "open"],
          "initialState": "closed",
          "blocking": { "movement": [], "vision": [] },
          "contents": { "states": ["open"], "rangeFeet": 5 },
          "discovery": { "secret": false, "revealedTo": "everyone" },
          "actions": [
            {
              "id": "unlock",
              "label": "Unlock with key",
              "players": true,
              "availableIn": ["closed"],
              "rangeFeet": 5,
              "side": "either",
              "unavailable": "disable",
              "conditions": [
                { "kind": "inventory", "requirement": { "capabilityId": "accessKey:crypt-door", "sources": ["character", "party"] } }
              ],
              "resolution": { "kind": "direct" },
              "effects": [{ "locked": false }]
            },
            {
              "id": "open",
              "label": "Open",
              "players": true,
              "availableIn": ["closed"],
              "rangeFeet": 5,
              "side": "either",
              "unavailable": "disable",
              "conditions": [{ "kind": "unlocked" }],
              "resolution": { "kind": "direct" },
              "effects": [{ "state": "open" }]
            },
            {
              "id": "close",
              "label": "Close",
              "players": true,
              "availableIn": ["open"],
              "rangeFeet": 5,
              "side": "either",
              "unavailable": "hide",
              "conditions": [],
              "resolution": { "kind": "direct" },
              "effects": [{ "state": "closed" }]
            }
          ]
        }
      }
    ]
  }
}
```

Send that to `preview_entity_interactions`, then add `operationId` and `previewHash` and send it to `save_entity_interactions`.

For a lever that opens a distant gate, give the lever's action a state effect whose `target` is the gate, and include both objects in the batch.

## Testing the player view

`preview_entity_interaction` evaluates the saved definition (or an unsaved `draft`) for the creature in `actorEntityId`. It returns the actions that creature would see, why any are hidden or disabled, and the planned effects. It never rolls, consumes an item or saves. Run it for a character with the key and one without before reporting success.

## Changing live state

`set_entity_interaction_state` is a runtime change at the table. Call it only when the DM asks.

```json
{
  "campaignId": "<campaignId>",
  "sceneId": "<crypt sceneId>",
  "target": { "kind": "prop", "entityId": "<chest entityId>" },
  "operationId": "3f8a6d1c-7b24-4e90-a5c3-9d0e2f4b6a78",
  "expectedRevision": "<revision from get_entity_interaction>",
  "patch": { "locked": false, "state": "open" }
}
```

`patch` takes `state`, `locked` and `revealedTo` (`everyone` or member ids from `get_entity_interaction`). Unlike an authoring declaration, opening an object this way reveals the ordinary loot bound to it. This is the tool for doors that have a saved interaction.

## Failures

| Message | Cause and fix |
| --- | --- |
| "Interaction authoring preview changed. Preview the batch again." | A host or linked object changed. Reload, rebuild, preview. |
| "Doors use open and closed states." | Door definitions need exactly those state names. |
| "Keep the object's current state in the available states." | The edit drops the state the object is in. Keep it, or assign a new `state` in the item. |
| "An effect refers to an unavailable state." / "A requirement refers to an unavailable state." | A linked object has no such state. Check `states` in `list_entity_interactions`. |
| "The opening is occupied. Move the token clear, then try again." | A creature stands where the object would start blocking. |
