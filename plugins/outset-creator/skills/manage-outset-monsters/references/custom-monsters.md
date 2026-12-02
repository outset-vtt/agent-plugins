# Custom monsters

How to write a `custom` source, author attacks and Multiattack, and patch rows with `update_monster`.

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

The tools show `source` and `patch` as open objects, but the server validates them against strict schemas. Call `get_authoring_payload_schema` with `contract: "monsterCreateSource"` before creating and `contract: "monsterPatch"` before updating. An unknown key fails the call.

## Source shapes

- `{ "kind": "compendium", "packId", "entryId", "overrides" }`. `overrides` accepts only `name`, `avatarImageDataUrl`, `ownerMemberIds` and `tokenDefaults`. The server builds the stat block. Use this whenever an installed entry is close, then patch the differences.
- `{ "kind": "custom", "draft" }`. You write the whole sheet. Do not paste an entry's data into a custom draft: the sheet loses its link to the entry, the stat block check and the compiled Multiattack.

`get_monster_compendium_entry` returns an installed entry with a creation seed in draft form. Read one to see how a real stat block is written.

## What the context tells you

`get_monster_authoring_context` returns:

- `rules.mode`: `rules` or `generic` (no rules system). In `generic` mode omit `draft.rules`.
- `rules.actorProfiles`: for each monster actor type, `writableAttributeIds`, `derivedAttributeIds`, `writableResourceIds` and `derivedResourceMaxIds`. Write only the writable ids.
- `rules.conditions`: the installed conditions you can reference.
- `validOwners`: the only member ids accepted in `ownerMemberIds`.
- `contractEnums`: the allowed values for action kinds, ability categories, field types, inventory categories and visibilities.
- `rulesActionV2Schema`: the schema for an action `pipeline`.

## Draft rows

`draft` needs `name`. Everything else is optional: `race`, `className`, `avatarImageDataUrl`, `ownerMemberIds` (default: the calling DM), `fields`, `resources`, `abilities`, `inventory`, `notes`, `rules`, `tokenDefaults`.

- Every row in a draft carries a `key` you choose (letters, digits, `.`, `_`, `-`, up to 120 characters). The server derives the stored row id from it. Do not send row ids, timestamps, `kind` or `lifecycle`.
- Field: `key`, `label`, `fieldType` (`text`, `number`, `boolean`, `longText`), `value`. Sheets you read back show the same value as `type`; drafts and patches send `fieldType`.
- Resource: `key`, `label`, `current`, `max`, `color` (hex, such as `#ef4444`). Optional `temp`, `visibility`, `bar`.
- Note: `key`, `title`, `body`, `visibility` (`dm`, `owners` or `everyone`). `visibility` is required.
- Inventory item: `key`, `name`, `category`, `quantity`, `actions`.
- `rules`: `systemId`, `actorType`, and optional `attributes`, `resources`, `conditions`. `actorType` must be a profile whose sheet kind is monster. A calculated attribute fails with "Rules attribute <id> is not writable."
- `tokenDefaults`: `assetId`, `creatureSize` (`tiny` to `gargantuan`), `rotation`, `scale`, `size`, `tags`, `blocksMovement`, `light`, `vision`, `visibility`. `assetId` must be an asset already in the campaign.

## Abilities and actions

An ability is an attack, trait or spell on the sheet. It needs `key`, `name`, `category` (`spell`, `feature` or `other`) and `actions`. Optional: `description` (up to 4,000 characters), `timing`, `tags`, `metadata`, `visibility`.

`timing` is `action`, `bonusAction`, `reaction`, `freeAction`, `passive`, `legendary` or `special`. Set it so the sheet groups the ability correctly and its main steps spend the right part of the turn.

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
- The checklist stops working when you edit the Multiattack `description`, or remove or duplicate one of the abilities it names. The DM then sees the printed rule and runs each move from its own ability. Warn the user first.
- Rules with a choice, a substitution or a variable count are always shown as the printed rule.
- For a custom monster, add an ability named "Multiattack" with `timing: "action"`, the rule in `description` and an empty `actions` list, and give each move its own ability. A custom draft cannot build the checklist; the DM runs each move from its own ability.

## A custom monster

```json
{
  "campaignId": "<campaignId>",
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

In `rules` mode, add `rules` with the system id, a monster `actorType` and values for ids in `writableAttributeIds`, and leave out hand-written rows for values the rules already supply (hit points become `rules.resources`).

## Patching with update_monster

`update_monster` merges. Fields you omit stay as they are. It works on a `persistent` sheet or on one token's `entityInstance`; a patch to a persistent sheet does not reach tokens already linked.

- Top-level `name`, `race`, `className`, `avatarImageDataUrl` and `ownerMemberIds` replace the stored value. `tokenDefaults` merges into the stored defaults key by key. `null` clears `race`, `className`, `avatarImageDataUrl` and `tokenDefaults`.
- `fields`, `resources`, `abilities`, `inventory` and `notes` each take `{ "upsert": [...], "removeIds": [...] }`. A row in `upsert` with an `id` replaces that existing row's values. A row with a `key` adds a new row. Nothing is removed unless its id is in `removeIds`.
- An upserted row must be complete (for an ability: `name`, `category` and `actions`). Copy the row from `get_monster`, change what you need, and send it back.
- Actions inside a patch row carry `id`, not `key`. In a new row (one with a `key`) choose each action `id` yourself; the server derives the stored id from it. In an existing row keep exactly the action ids `get_monster` returned: you can change their contents but not add or drop actions. To change the set of actions, put the old row in `removeIds` and add a new row with a `key`.
- `rules` in a patch takes `attributes`, `resources` and `conditions` only. Attributes and resources merge by id; `conditions` replaces the whole list. The rules system and actor type of a sheet cannot change.
- Rows the rules own cannot be upserted or removed; change them through `rules`.

Set one token's hit points to 80 and add a Bone Club attack (+7 to hit, 2d8 + 5 bludgeoning):

```json
{
  "campaignId": "<campaignId>",
  "operationId": "f3b7d9a2-6c1e-4a58-8e04-2d9c5b1a7f36",
  "monsterId": "<entityInstance id>",
  "monsterRevision": "<monsterRevision from get_monster>",
  "patch": {
    "rules": { "resources": { "hp": { "current": 80, "max": 80 } } },
    "abilities": {
      "upsert": [
        {
          "key": "bone-club",
          "name": "Bone Club",
          "category": "feature",
          "timing": "action",
          "description": "Melee attack, reach 5 ft.",
          "actions": [
            { "id": "attack", "label": "Attack", "kind": "attack", "roll": { "expression": "1d20 + 7", "label": "Bone Club Attack" } },
            { "id": "damage", "label": "Bludgeoning Damage", "kind": "damage", "roll": { "expression": "2d8 + 5", "damageType": "bludgeoning" } }
          ]
        }
      ]
    }
  }
}
```

Hit points: when the sheet has `rules`, read the resource id from the sheet's `rules.resources` (`hp` in the SRD rules) and patch it through `patch.rules.resources`. Send `max` only when the id is not in the profile's `derivedResourceMaxIds`, and keep `current` at or below `max`. When the sheet has no `rules`, upsert the hit point row in `resources` by its `id`.

## Errors

| Message | Fix |
| --- | --- |
| "Monster creation context is stale. Current revision: ..." | Reload the context and resend with the new `creationRevision` and a new `operationId`. |
| "Monster authoring is blocked: ..." | A blocking diagnostic. Report it; the DM fixes the campaign's rules. |
| "This monster's source is not installed." | The `packId` or `entryId` is not in the campaign. List entries again. |
| "Nested monster row <id> does not exist." | The upsert `id` is wrong. Re-read the sheet. |
| "Nested monster key <key> is already in use." | Choose another `key`, or upsert the existing row by `id`. |
| "Rules state cannot be added by update. ..." | The sheet has no `rules`; patch its `resources` rows instead. |
| "Nested action ids on <id> are server-owned..." | Keep the same action ids, or remove the row and add a new one. |
| "Rules-owned row <id> must be changed through the semantic rules patch." | Change the value in `patch.rules`. |
