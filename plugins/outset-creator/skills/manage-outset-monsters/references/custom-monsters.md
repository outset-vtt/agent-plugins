# Custom monsters

How to write a `custom` source for `create_monster` or `create_monster_for_token`, how to author attacks and Multiattack, and how `update_monster` patches rows.

## Contents

- [Load the schema first](#load-the-schema-first)
- [Source shapes](#source-shapes)
- [What the context tells you](#what-the-context-tells-you)
- [Draft rows](#draft-rows)
- [Abilities and actions](#abilities-and-actions)
- [Multiattack](#multiattack)
- [A custom monster](#a-custom-monster)
- [Patching with update_monster](#patching-with-update_monster)
- [Errors](#errors)

## Load the schema first

`create_monster`, `create_monster_for_token` and `update_monster` show `source` and `patch` as open objects. The server validates them against strict schemas. Call `get_authoring_payload_schema` with `contract: "monsterCreateSource"` before creating and `contract: "monsterPatch"` before updating, and build the payload from what it returns. An unknown key fails the call.

## Source shapes

- `{ "kind": "compendium", "packId", "entryId", "overrides" }`. `overrides` accepts only `name`, `avatarImageDataUrl`, `ownerMemberIds` and `tokenDefaults`. The server builds the stat block and records where it came from. Use this whenever an installed entry is close, then patch the differences.
- `{ "kind": "custom", "draft" }`. You write the whole sheet. Do not paste an entry's data into a custom draft: the sheet loses its link to the entry, the stat block check and the compiled Multiattack.

`get_monster_compendium_entry` returns an installed entry with a creation seed in draft form. Read one to see how a real stat block is written.

## What the context tells you

`get_monster_authoring_context` returns:

- `creationRevision`: send it with every create call.
- `rules.mode`: `rules` when the campaign has a rules system, `generic` when it has none. In `generic` mode omit `draft.rules`.
- `rules.actorProfiles`: for each monster actor type, `writableAttributeIds`, `derivedAttributeIds`, `writableResourceIds` and `derivedResourceMaxIds`. Write only the writable ids.
- `rules.conditions`: the installed conditions you can reference.
- `validOwners`: the only member ids accepted in `ownerMemberIds`.
- `contractEnums`: the allowed values for action kinds, ability categories, field types, inventory categories and visibilities.
- `rulesActionV2Schema`: the schema for an action `pipeline`.
- `diagnostics`: any entry with `blocking: true` stops creation.

## Draft rows

`draft` needs `name`. Everything else is optional: `race`, `className`, `avatarImageDataUrl`, `ownerMemberIds`, `fields`, `resources`, `abilities`, `inventory`, `notes`, `rules`, `tokenDefaults`.

- Every row in a draft carries a `key` you choose (letters, digits, `.`, `_`, `-`, up to 120 characters). The server derives the stored row id from it. Do not send row ids, timestamps, `kind` or `lifecycle`.
- Field: `key`, `label`, `fieldType` (`text`, `number`, `boolean`, `longText`), `value`. Sheets you read back show the same value as `type`; drafts and patches send `fieldType`.
- Resource: `key`, `label`, `current`, `max`, `color` (hex, such as `#ef4444`). Optional `temp`, `visibility`, `bar`.
- Note: `key`, `title`, `body`, `visibility` (`dm`, `owners` or `everyone`). `visibility` is required.
- Inventory item: `key`, `name`, `category`, `quantity`, `actions`.
- `rules`: `systemId`, `actorType`, and optional `attributes`, `resources`, `conditions`. `actorType` must be a profile whose sheet kind is monster. A calculated attribute fails with "Rules attribute <id> is not writable."
- `tokenDefaults`: `assetId`, `creatureSize` (`tiny` to `gargantuan`), `rotation`, `scale`, `size`, `tags`, `blocksMovement`, `light`, `vision`, `visibility`. `assetId` must be an asset already in the campaign.

Owners default to the calling DM.

## Abilities and actions

An ability is an attack, trait or spell on the sheet. It needs `key`, `name`, `category` (`spell`, `feature` or `other`) and `actions`. Optional: `description` (up to 4,000 characters), `timing`, `tags`, `metadata`, `visibility`.

`timing` says when the ability is used and what it spends: `action`, `bonusAction`, `reaction`, `freeAction`, `passive`, `legendary` or `special`. Set it so the sheet groups the ability correctly and its main steps spend the right part of the turn.

Each entry in `actions` is one roll or step the DM can click. It needs `key` and `label` (up to 60 characters). Optional:

- `kind`: `attack`, `save`, `damage`, `healing` or `utility`.
- `roll`: `expression` (dice text such as `1d20 + 5` or `2d6 + 3`), optional `label` and `damageType`.
- `description`: up to 1,000 characters.
- `repeat`: `{ "count": n }` to roll the step several times.
- `followUp`: `true` marks a step that follows the main one, such as an extra effect after a hit.
- `pipeline`: a full rules action built from `rulesActionV2Schema`, for steps that spend resources, apply conditions or target areas. Use it only when a plain `roll` cannot express the step. The server compiles it against the actor profile and rejects ids it does not know.

A weapon attack is one ability with two actions: an `attack` step that rolls to hit and a `damage` step.

## Multiattack

- A compendium monster keeps its Multiattack as an ability named "Multiattack" with the printed rule in `description`. When the rule is a fixed count of named moves ("The vampire makes two Claw attacks and uses Bite."), the app runs it as a turn checklist of those moves.
- That checklist is tied to the stat block. It stops matching when you edit the Multiattack `description`, or rename, remove or duplicate one of the abilities it names. The DM then sees the printed rule and runs each move from its own ability. Warn the user first.
- Rules with a choice, a substitution or a variable count are always shown as the printed rule.
- For a custom monster, add an ability named "Multiattack" with `timing: "action"`, the rule in `description` and an empty `actions` list, and give each move its own ability. No draft field builds the checklist.

## A custom monster

```json
{
  "campaignId": "c_4f1d2a",
  "operationId": "8c2a6f10-4d7b-4e39-b1a5-9e0d3c7f2b64",
  "creationRevision": "<creationRevision from the context>",
  "source": {
    "kind": "custom",
    "draft": {
      "name": "Ash Hound",
      "resources": [
        { "key": "hp", "label": "Hit points", "current": 26, "max": 26, "color": "#ef4444" }
      ],
      "abilities": [
        {
          "key": "multiattack",
          "name": "Multiattack",
          "category": "feature",
          "timing": "action",
          "description": "The hound makes two Bite attacks.",
          "actions": []
        },
        {
          "key": "bite",
          "name": "Bite",
          "category": "feature",
          "timing": "action",
          "description": "Melee attack, reach 5 ft. On a hit the target takes fire damage.",
          "actions": [
            { "key": "attack", "label": "Attack", "kind": "attack", "roll": { "expression": "1d20 + 5", "label": "Bite Attack" } },
            { "key": "damage", "label": "Fire Damage", "kind": "damage", "roll": { "expression": "2d6 + 3", "label": "Fire Damage", "damageType": "fire" } }
          ]
        }
      ],
      "notes": [
        { "key": "tactics", "title": "Tactics", "body": "Flees below 8 hit points.", "visibility": "dm" }
      ]
    }
  }
}
```

In a campaign with a rules system, add `rules` with the context's `systemId`, a monster `actorType` and values for ids in `writableAttributeIds`, and leave out hand-written rows for values the rules already supply.

## Patching with update_monster

`update_monster` merges. Fields you omit stay as they are. It works on a `persistent` sheet or on one token's `entityInstance`; a patch to a persistent sheet does not reach tokens already linked.

- Top-level `name`, `race`, `className`, `avatarImageDataUrl`, `ownerMemberIds` and `tokenDefaults` replace the stored value. `null` clears `race`, `className`, `avatarImageDataUrl` and `tokenDefaults`.
- `fields`, `resources`, `abilities`, `inventory` and `notes` each take `{ "upsert": [...], "removeIds": [...] }`. A row in `upsert` with an `id` replaces that existing row's values. A row with a `key` adds a new row. Nothing is removed unless its id is in `removeIds`.
- An upserted row must be complete (for an ability: `name`, `category` and `actions`). Copy the row from `get_monster`, change what you need, and send it back.
- Actions inside a patch row carry `id`, not `key`. When you upsert an existing ability or item, keep exactly the same action ids; you can change their contents but not add or drop actions. To change the set of actions, put the old row in `removeIds` and add a new row with a `key`.
- `rules` in a patch takes `attributes`, `resources` and `conditions` only. The rules system and actor type of a sheet cannot change.
- Rows the rules own cannot be upserted or removed; change them through `rules`.

Lower one token's hit points:

```json
{
  "campaignId": "c_4f1d2a",
  "operationId": "f3b7d9a2-6c1e-4a58-8e04-2d9c5b1a7f36",
  "monsterId": "<entityInstance id>",
  "monsterRevision": "<monsterRevision from get_monster>",
  "patch": { "rules": { "resources": { "hp": { "current": 12 } } } }
}
```

Use `patch.rules.resources` when the resource is in `writableResourceIds`; otherwise upsert the resource row.

## Errors

| Message | Fix |
| --- | --- |
| "Monster creation context is stale. Current revision: ..." | Reload the context and resend with the new `creationRevision` and a new `operationId`. |
| "Monster authoring is blocked: ..." | A blocking diagnostic. Report it; the DM fixes the campaign's rules. |
| "This monster's source is not installed." | The `packId` or `entryId` is not in the campaign. List entries again. |
| "Nested monster row <id> does not exist." | The upsert `id` is wrong. Re-read the sheet. |
| "Nested monster key <key> is already in use." | Choose another `key`, or upsert the existing row by `id`. |
| "Nested action ids on <id> are server-owned..." | Keep the same action ids, or remove the row and add a new one. |
| "Rules-owned row <id> must be changed through the semantic rules patch." | Change the value in `patch.rules`. |
| "Operation <id> was already used with different input." | New input needs a new `operationId`. |
