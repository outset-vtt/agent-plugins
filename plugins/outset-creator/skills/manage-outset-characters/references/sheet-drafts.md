# Sheet drafts

What `create_actor` accepts in `draft`, what `update_actor` accepts in `patch`, and how campaign items reach a sheet.

## Contents

- [Draft and patch fields](#draft-and-patch-fields)
- [Row lists](#row-lists)
- [Rules values](#rules-values)
- [Character on a character type](#character-on-a-character-type)
- [Stat block adoption](#stat-block-adoption)
- [Token defaults](#token-defaults)
- [Lighting a carried item](#lighting-a-carried-item)
- [Campaign items](#campaign-items)

## Draft and patch fields

Both objects are strict: an unknown key fails the call.

| Field | In `draft` | In `patch` | Notes |
| --- | --- | --- | --- |
| `kind` | required | not allowed | `character` or `npc`. Fixed after creation. |
| `name` | required | optional | 1 to 80 characters. |
| `race`, `className` | optional | optional, `null` clears | Up to 60 characters each. Display labels only. For an NPC, `className` works well as a job title. |
| `avatarImageDataUrl` | optional | optional, `null` clears | An image data URL for the portrait. |
| `ownerMemberIds` | optional | not allowed | Use `set_actor_owners` after creation. Omitted on create means the calling DM. Every id must be a `memberId` from `get_actor_authoring_context`. |
| `fields`, `resources`, `abilities`, `inventory`, `notes` | optional | optional | Row lists. See below. |
| `rules` | optional | optional | Rules values. See below. |
| `compendiumSource` | optional, NPC only | optional | `{ "packId", "entryId" }` of an installed monster stat block. Cannot be combined with `rules`, `fields`, `resources` or `abilities`. |
| `tokenDefaults` | optional | optional | How the sheet's token looks when placed. |
| `setItemLit` | not allowed | optional | Lights or douses one carried item. |

A patch needs at least one field. A draft with neither `rules` nor `compendiumSource` creates a sheet with no rules. It holds notes and inventory but has no stat block.

## Row lists

The tool schema accepts any object as a row, and the server stores the rows you send. Use the row shape that `get_actor` returns in `sheet`. The safest way to add a row is to copy an existing row of the same list and change its `id` and values.

- Every row needs an `id` that is unique in its list. You choose it.
- In `patch`, a list replaces the stored list. Read the sheet, change the list in memory, and send the whole list.
- Note: `id`, `title`, `body`, `visibility`. `visibility` is `dm`, `owners` or `everyone`; a note without it is saved as `owners`.
- Inventory item: `id`, `name`, `category`, `quantity`, `actions` (an array, empty when the item has no rolls). `category` is one of `weapon`, `armor`, `gear`, `consumable`, `tool`, `magicItem`, `other`; an unknown category is saved as `other`. Optional keys seen on returned rows include `description`, `equipped`, `weight`, `charges` and `light`.
- Field: `id`, `label`, `type`, `value`. `type` is `text`, `number`, `boolean` or `longText`.
- Resource: `id`, `label`, `current`, `max`, `color` (a hex color such as `#ef4444`).
- Ability: `id`, `name`, `category` (`spell`, `feature` or `other`), `description`, `actions`. Copy an attack from a stat block sheet to see a complete action.

On a sheet that has rules, some `fields` and `resources` rows carry a `templateId` that starts with `rules:`. Those rows are owned by the rules. Send them back unchanged when you replace the list. Changing, removing or adding one fails with "Rules-owned field rows must be changed through the semantic rules draft." Change their values through `rules` instead.

## Rules values

`rules` ties the sheet to the campaign's installed rules system.

```json
{
  "systemId": "dnd-srd-5-2-1",
  "actorType": "character",
  "attributes": { "strength": 8, "dexterity": 16 },
  "resources": { "hp": { "current": 9, "max": 9 } },
  "conditions": []
}
```

- `systemId` must equal `rules.systemId` from `get_actor_authoring_context`. `actorType` must be an `id` from `rules.actorTypes`. A `character` sheet accepts only types whose `sheetKind` is `character`. An `npc` sheet accepts `character`, `npc` or `monster` types.
- `attributes` maps attribute ids to values. Only attributes the rules do not calculate are writable. A calculated or unknown id fails with "Rules attribute <id> is derived or unavailable." To find ids, read `sheet.rules.attributes` on an existing sheet of the same type. That map also lists calculated values, so expect the server to name any id you cannot write.
- `resources` maps resource ids to an object with `current`, `max` and `temp`. An unknown id fails with "Rules resource <id> is unavailable."
- `conditions` is a list of `{ "id" }` objects naming installed conditions.
- In `patch.rules`, repeat the sheet's current `systemId` and `actorType`; a different value fails with "An ordinary edit cannot replace the actor's adopted rules." `attributes` merge into the stored values, each named resource merges, and `conditions` replaces the stored list when present.

For a monster type, `get_monster_authoring_context` (scope `monsters:read`) lists the writable values.

## Character on a character type

Use this for an NPC who acts like an adventurer, or for a blank player character sheet. To create a player character with a class and levels, use `build_character` instead; read [character builds](character-builds.md).

```json
{
  "campaignId": "<campaignId>",
  "actorId": "pc-tovin-reed",
  "draft": {
    "kind": "character",
    "name": "Tovin Reed",
    "race": "Halfling",
    "className": "Rogue",
    "ownerMemberIds": ["<memberId>"],
    "rules": {
      "systemId": "dnd-srd-5-2-1",
      "actorType": "character",
      "attributes": {
        "strength": 8, "dexterity": 16, "constitution": 14,
        "intelligence": 12, "wisdom": 10, "charisma": 13
      },
      "resources": { "hp": { "current": 10, "max": 10 } }
    }
  }
}
```

In SRD 5.2.1 the six ability scores and `experience` are writable, and `hp` is a resource. `level`, `armorClass` and the spell attack and save values are calculated and are rejected.

No draft or patch field sets class levels, subclass, class features, spells, species or background. `className: "Rogue"` only labels the sheet, and a sheet created here starts with no class. `build_character` creates a character with its class and levels. On an existing sheet, the owner or a DM uses **Level Up** in the Outset app. Do not type class features into `abilities` in place of a class: nothing calculates from them.

A sheet with a class keeps its class data through `update_actor`, because `patch.rules` only touches `attributes`, `resources` and `conditions`. Its class features and spells are rows in `abilities`, so replacing that list removes them.

## Stat block adoption

- At creation: `draft.compendiumSource` on an NPC. The stat block supplies rules, fields, resources, abilities and a token profile. Your `name`, `race`, `className`, `notes`, `inventory`, owners and `tokenDefaults` are applied on top.
- In place: `patch.compendiumSource` on an NPC that has no `rules`. Name, notes, inventory, owners and an existing token are kept; fields, resources and abilities are replaced by the stat block's. Any other sheet fails with "Only an NPC without rules can adopt a stat block."
- "This monster's source is not installed" means the `packId` or `entryId` is not in the campaign. Call `list_monster_compendium_entries` again (`query` matches part of a name) and use the exact `packId` and `id` it returns. If the pack is missing, the DM installs that rules source for the campaign in the app.

## Token defaults

`tokenDefaults` keys: `assetId`, `creatureSize` (`tiny`, `small`, `medium`, `large`, `huge`, `gargantuan`), `rotation`, `scale`, `size` (each a three-number array), `tags`, `blocksMovement`, `light`, `vision`, `visibility`, `visible`.

Omit it for the standard token; a stat block brings its own size. In a patch it replaces the token profile and keeps the placement. `assetId` must be a character or NPC model already in the campaign; the server does not check it, so a wrong id leaves the token without its model. The reliable way to give a sheet a custom look is to link it to a token that already has that look: linking saves the token's appearance on the sheet.

## Lighting a carried item

`patch.setItemLit` takes `{ "itemId", "lit" }`. Lighting one item from a stack splits one lit item off the stack. The item must have a `light`; otherwise the call fails with "That item gives off no light. Give it a light first."

## Campaign items

A campaign item is a reusable definition in the DM's private catalogue, such as a quest key or a signature weapon. A definition is not on any sheet. Copies placed in an inventory are snapshots, so editing or archiving a definition never changes copies that already exist.

| Job | Tool | Scope |
| --- | --- | --- |
| Page definitions and installed compendium items | `list_campaign_items` (`offset`, `limit`) | `scenes:read` |
| Read one definition with its full bundle and `revision` | `get_campaign_item` | `scenes:read` |
| Create, edit, archive or restore a definition | `save_campaign_item` | `scenes:write` |

To save a definition:

1. Call `get_authoring_payload_schema` with `contract: "campaignItemDefinition"` and build `draft` from it. The draft holds `archived` and a `bundle` with `schemaVersion: 1`, `rootItemId` and `items`. Each item uses the inventory item shape above.
2. Call `save_campaign_item` with an `id` you choose, a fresh UUID v4 `operationId`, and `expectedRevision: 0` to create. To update, archive (`draft.archived: true`) or restore, send the exact `revision` from `get_campaign_item`.
3. If the response is lost, repeat the identical request with the same `operationId`.

To put an item on a character or NPC sheet with these tools, read the sheet, append the bundle's item rows to `inventory` with ids that are unique on that sheet, and send the full list with `update_actor`. On the root row add `campaignItemRef` with `definitionId` and `revision` so the copy records where it came from. An archived definition should not be copied. Loot containers and transfers to party inventory belong to the `add-outset-traps-loot-and-doors` skill.
