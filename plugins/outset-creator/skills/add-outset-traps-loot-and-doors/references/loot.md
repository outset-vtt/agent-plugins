# Loot containers and inventory

## Contents

- How loot works
- Tools
- Container fields
- Entry kinds
- Worked example
- Revealing and handing out loot at the table
- Failures

## How loot works

A loot container is a private record attached to one scene entity (a prop or a creature). It holds entries: items, currency and keys. Players receive only containers attached to entities they can see, and only the entries marked `revealed`. Concealed entries and search check details never reach a player.

Authoring never reveals, searches, opens or hands out anything. Entries added by a batch start `concealed`; entries that already exist keep their current visibility.

A container has no lock of its own. Who can reach the contents is decided by `access`:

- `unrestricted`: an open pile. A player with a character next to the entity can reach it.
- `interaction`: the contents belong to an object (a chest prop, a door, a creature). That object's interaction decides open, closed and locked, and its definition must declare `contents` (the states in which contents are reachable, and the reach in feet). A saved definition without `contents` keeps players out. Save the interaction before or after the container; neither order reveals anything. See [interactions](interactions.md).

When an unlocked object moves into a state that allows contents, ordinary entries are revealed. A container with a `searchCheck` stays concealed until a successful search.

## Tools

| Tool | Use |
| --- | --- |
| `discover_inventory_capabilities` | Returns `items` (`packId`, `entryId`, `name` for every installed item, sorted by pack then name), `currencies` (`id`, `label`, `abbreviation`), `checks`, `ownerKinds` and `semanticCapabilities` (capability ids already carried by characters or the party). |
| `get_inventory_compendium_entry` | Returns the `snapshot` for one installed item. Paste it unchanged into a `compendiumItem` entry. |
| `list_loot_containers`, `get_loot_container` | Full private containers with integer `revision`, `discoveryState`, `searchState`, `depletionState` and entries. |
| `preview_loot_container_batch` | Stores the batch and returns `baseRevision`, `previewHash`, `changes` and `unchangedContainerIds`. |
| `apply_loot_container_batch` | Applies the stored preview. Send `campaignId`, `operationId`, `baseRevision`, `previewHash` only. |
| `search_loot_container` | Resolves the search check; success reveals contents. Play only. |
| `set_loot_visibility` | Reveals or conceals all remaining entries. Play only. |
| `transfer_loot` | Moves exact quantities to a character or the party. Play only. |
| `get_loot_transfer_operation` | Polls a transfer. |

## Container fields

Each `upsert` carries a full `container`. An update replaces the entry list, so start from `get_loot_container` and resend every entry you want to keep, with its existing `id`.

| Field | Notes |
| --- | --- |
| `schemaVersion` | Always `1`. |
| `id` | You choose it. Reuse it to update. |
| `sceneId`, `entityId` | The scene and the prop or creature the container sits on. `sceneId` must equal the batch `sceneId`. |
| `name` | Shown to players who can see the container. Do not put secrets in it. |
| `searchCheck` | Optional `{ semantic, dc }` with a value from `checks`, such as `perception` or `investigation` in the SRD 5.2.1 rules. |
| `access` | `{ "kind": "unrestricted" }`, or `{ "kind": "interaction", "target": ... }` where the target is a `prop`, `creature`, `rasterDoor` or `modularTerrain` in the same scene. Required. |
| `entries` | Up to 250 entries. |

## Entry kinds

Every entry has `id` (unique in the container), `kind`, `quantity` and `provenance` (`sourceKind` is `manual`, `import`, `mcp` or `rulesCompendium`).

| Kind | Extra fields |
| --- | --- |
| `compendiumItem` | `snapshot` from `get_inventory_compendium_entry`: `reference`, `item`, `contentHash`. Do not edit it. |
| `currency` | `currency.denominationId` from `currencies[].id` (`cp`, `sp`, `ep`, `gp`, `pp` in the SRD 5.2.1 rules); optional `label` and `abbreviation`. |
| `progressionItem` | `snapshot.item` (`id`, `name`, `category`, `quantity`, `actions`) and `snapshot.capabilities`: one or more `{ id, use }`. Use this for keys and quest items. |

A capability is how a key opens a door. The door or interaction requires a `capabilityId`; any item carrying that id satisfies it. Choose an id such as `accessKey:crypt-door` and use the same string on both sides. `use` is `retained` (the item stays), `consumed` (used up) or `charged` (spends `chargeAmount`). A door `accessRequirement` needs a `retained` capability.

Item `category` is one of `weapon`, `armor`, `gear`, `consumable`, `tool`, `magicItem`, `other`.

## Worked example

A chest prop holding 120 gold, one healing potion and the crypt key. Contents are reachable when the chest's interaction is open.

1. `discover_inventory_capabilities`. Find the potion by `name` in `items` and the gold id in `currencies`. In the SRD 5.2.1 rules the potion is `packId: "dnd-srd-5-2-1-equipment"`, `entryId: "potion-of-healing"`, and gold is `gp`.
2. `get_inventory_compendium_entry` with `campaignId` and that `packId` and `entryId`. Keep the returned `snapshot` (`reference`, `item`, and `contentHash` when the pack has one).
3. `preview_loot_container_batch`:

```json
{
  "campaignId": "<campaignId>",
  "sceneId": "<crypt sceneId>",
  "operationId": "0b6f7d52-1c3e-4a9b-8f20-5d7e1a2c4b66",
  "operations": [
    {
      "kind": "upsert",
      "container": {
        "schemaVersion": 1,
        "id": "loot-crypt-chest",
        "sceneId": "<crypt sceneId>",
        "entityId": "<chest entityId>",
        "name": "Iron-bound chest",
        "access": { "kind": "interaction", "target": { "kind": "prop", "entityId": "<chest entityId>" } },
        "entries": [
          {
            "id": "gold",
            "kind": "currency",
            "quantity": 120,
            "provenance": { "sourceKind": "mcp" },
            "currency": { "denominationId": "gp" }
          },
          {
            "id": "potion",
            "kind": "compendiumItem",
            "quantity": 1,
            "provenance": { "sourceKind": "rulesCompendium" },
            "snapshot": {
              "reference": { "systemId": "dnd-srd-5-2-1", "packId": "dnd-srd-5-2-1-equipment", "entryId": "potion-of-healing", "entryType": "item", "source": "SRD 5.2.1 (CC-BY-4.0)" },
              "item": {
                "id": "compendium-dnd-srd-5-2-1-item-potion-of-healing",
                "name": "Potion of Healing",
                "category": "consumable",
                "quantity": 1,
                "actions": [{ "id": "drink", "label": "Drink Potion of Healing", "kind": "healing", "roll": { "expression": "2d4 + 2", "label": "Healing" }, "itemQuantityAmount": 1 }]
              }
            }
          },
          {
            "id": "crypt-key",
            "kind": "progressionItem",
            "quantity": 1,
            "provenance": { "sourceKind": "mcp" },
            "snapshot": {
              "item": { "id": "crypt-key", "name": "Tarnished crypt key", "category": "gear", "quantity": 1, "actions": [] },
              "capabilities": [{ "id": "accessKey:crypt-door", "use": "retained" }]
            }
          }
        ]
      }
    }
  ]
}
```

The potion `item` is shortened here. Send the whole `snapshot` the server returned, unchanged: it also carries the description, weight and source reference the character sheet needs. The entry `quantity` (not `item.quantity`) sets how many are in the chest.

4. Show the user the `changes`. After approval, `apply_loot_container_batch` with the same `operationId`, the `baseRevision` and the `previewHash`.
5. `get_loot_container` with `containerId: "loot-crypt-chest"`. Every entry reads `visibility: "concealed"`.

For the chest to open for players, the prop needs an interaction whose `contents.states` includes its open state. For a pile on the floor, use `"access": { "kind": "unrestricted" }` and skip the interaction.

To remove a container, send `{ "kind": "remove", "containerId": "...", "expectedRevision": <revision> }`.

## Revealing and handing out loot at the table

Use these only when the DM asks during play. Each takes a fresh UUID v4 `operationId` and the container's current integer revision.

These calls act as the DM, so they reach the contents even while the bound object is closed or locked, and `transfer_loot` can move entries that are still concealed. Players are still held to the object's state, their reach and what is revealed.

- `set_loot_visibility` with `revealed: true` shows every remaining entry. `revealed: false` conceals them again. Nothing is transferred.
- `search_loot_container` rolls the `searchCheck` for the creature in `actorEntityId` (required when the container has a check). Success reveals the contents. A container without a check is revealed by the call.
- `transfer_loot` moves entries out:

```json
{
  "campaignId": "<campaignId>",
  "operationId": "c9a1e4f7-62b0-4d35-a8c1-3f5b7e9d0a12",
  "source": { "kind": "sceneContainer", "campaignId": "<campaignId>", "sceneId": "<crypt sceneId>", "containerId": "loot-crypt-chest" },
  "destination": { "kind": "party", "campaignId": "<campaignId>" },
  "expectedSourceRevision": 2,
  "selections": [{ "entryId": "gold", "quantity": 120 }],
  "postReceiptToChat": true
}
```

For one character, use `"destination": { "kind": "character", "campaignId": "...", "actorSheetId": "..." }`. Take `actorSheetId` from the character's token in `get_scene` or from `list_campaign_actors`. `containerItemId` puts the items inside a bag that character or the party already carries.

The result has `status` `pending`, `completed` or `failed`. While `pending`, poll `get_loot_transfer_operation` with the same `operationId`. `completed` and `failed` are terminal; `failed` carries `error`. A container emptied by transfers reads `depletionState: "looted"`.

Retrying `transfer_loot` with the same id and input returns the same receipt and never grants twice. After an uncertain response, retry with the same id; do not start a new transfer.

## Failures

| Message | Cause and fix |
| --- | --- |
| "Loot container changed. Refresh it and try again." | Stale revision. `get_loot_container`, then retry with a new operation id. |
| "Choose a character for this search check." | Pass `actorEntityId` for a creature with a sheet. |
| "There is not enough currency to transfer." | Reload the container and select at most the remaining quantity. |
| "Loot transfer operation ID was already used with different input." | Use a new UUID v4 for the changed transfer. |
