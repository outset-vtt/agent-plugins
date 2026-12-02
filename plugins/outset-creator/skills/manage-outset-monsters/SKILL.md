---
name: manage-outset-monsters
description: Manage monster sheets and monster tokens in an Outset campaign through MCP. Use for "add goblins to the scene", placing compendium monsters, reusable or custom monsters, stat block edits, linking a sheet to a token, revision conflicts, and link cleanup. Not for named NPCs or player characters (use manage-outset-characters) or maps, props and terrain (use build-outset-scenes).
---

# Manage Outset monsters

Create, place, edit, link and delete monster sheets in an Outset campaign. Monsters are for unnamed crowds and combat-only creatures. Every monster token fights from its own sheet, so damage to one goblin never touches another.

## Before you start

- Tools: `list_monster_campaigns`, `get_monster_authoring_context`, `get_authoring_payload_schema`, `list_monster_compendium_entries`, `get_monster_compendium_entry`, `list_campaign_monsters`, `get_monster`, `create_monster`, `update_monster`, `delete_monster`, `create_monster_for_token`, `link_monster_to_token`, `unlink_monster_from_token`, `get_monster_operation`, `place_compendium_monsters`.
- Scopes: reads need `monsters:read`. Writes need `monsters:read` and `monsters:write`. `place_compendium_monsters` also needs `scenes:write`. Finding token ids with `get_scene` needs `scenes:read`.
- The caller must be a DM of the campaign. None of these tools generates content or spends credits.
- If the Outset tools are missing, read the `use-outset` skill.

Start with `list_monster_campaigns`, then `get_monster_authoring_context`. Keep its `creationRevision`, `validOwners` and `diagnostics`. A diagnostic with `blocking: true` stops creation until the DM fixes the campaign's rules; existing monsters stay editable.

## Two kinds of sheet

- `persistent`: a reusable sheet in the campaign. It is a source to copy from, never a token's live state.
- `entityInstance`: the sheet of one token. Combat changes land here. Later edits to the persistent source do not reach it.

## Which tool

| Job | Tool |
| --- | --- |
| Put compendium monsters on a scene as new tokens | `place_compendium_monsters` |
| Make a reusable sheet from a compendium entry or a custom draft | `create_monster` |
| Give an existing unlinked monster token a new sheet | `create_monster_for_token` |
| Give an existing unlinked monster token a copy of a reusable sheet | `link_monster_to_token` |
| Change a sheet | `update_monster` |
| Take the sheet off a token | `unlink_monster_from_token` |
| Remove a sheet | `delete_monster` |

`create_monster_for_token` and `link_monster_to_token` do not create tokens. Tokens come from `place_compendium_monsters` or from a scene build (see `build-outset-scenes`).

## Place compendium monsters on a scene

`place_compendium_monsters` creates up to 250 tokens in one call, each with its own `entityInstance` sheet built from the compendium entry.

```json
{
  "campaignId": "c_4f1d2a",
  "sceneId": "scene-crypt",
  "placements": [
    {
      "operationId": "3e8c1b7a-5d2f-4a96-b0c4-7f1e9d2a6b35",
      "entityId": "goblin-1",
      "packId": "dnd-srd-5-2-1-monsters",
      "entryId": "goblin-warrior",
      "horizontalPosition": [6, 10],
      "name": "Goblin 1"
    },
    {
      "operationId": "a47d0e92-1c6b-4f38-9a5e-2b8c7d4f1e60",
      "entityId": "goblin-2",
      "packId": "dnd-srd-5-2-1-monsters",
      "entryId": "goblin-warrior",
      "horizontalPosition": [8, 10],
      "name": "Goblin 2"
    }
  ]
}
```

- Take `packId` and the entry `id` (sent as `entryId`) from `list_monster_compendium_entries`. `stableSrdId` alone is accepted in place of both.
- `entityId` is a new token id you choose. It fails if the scene already has that id. Each placement needs its own UUID v4 `operationId`.
- `horizontalPosition` is world `[x, z]` of the token's footprint origin. `altitude` defaults to 0, on the ground.
- `collectionItemId` swaps in the look of a monster Collection item the caller owns (find it with `list_scene_build_inputs`). Stats still come from the compendium entry.
- `visibility` hides a token from players. It needs `audience`, `selectedMemberIds`, `gmPresentation` and `playerMechanics`; a hidden ambusher uses `audience: "gmOnly"`, an empty `selectedMemberIds` and a `concealmentReason` such as `secret`.
- The call is finished when it returns: each entry in `placements` has `status: "succeeded"` and the new `monsterId`. If it errors partway, repeat the identical call; finished placements return their saved result.

## Create from a compendium entry, then link to a token

1. `get_authoring_payload_schema` with `contract: "monsterCreateSource"`. `create_monster` shows `source` as an open object, but the server validates it against this schema.
2. `list_monster_compendium_entries` for the `packId` and entry `id`.
3. `create_monster`:

```json
{
  "campaignId": "c_4f1d2a",
  "operationId": "5b9e2d14-8a3c-4e7f-9c06-1d4a7b2e8f53",
  "creationRevision": "<creationRevision from the context>",
  "source": {
    "kind": "compendium",
    "packId": "dnd-srd-5-2-1-monsters",
    "entryId": "ogre",
    "overrides": { "name": "Cave Ogre" }
  }
}
```

4. Keep `sheet.id` and `monsterRevision` from the result.
5. `get_scene` to find the monster token's entity id. The token must be unlinked.
6. `link_monster_to_token`:

```json
{
  "campaignId": "c_4f1d2a",
  "sceneId": "scene-crypt",
  "entityId": "token-ogre",
  "operationId": "d1f6a3c8-2e9b-4b05-a7d2-6c3e0f9b4a18",
  "expectedActorSheetId": null,
  "monsterId": "<sheet.id from step 4>",
  "monsterRevision": "<monsterRevision from step 4>"
}
```

7. Poll `get_monster_operation` with the same `operationId` until `status` is `succeeded`, `failed` or `conflicted`. `queued` and `running` are not done.
8. The result's `monsterId` is the token's new `entityInstance`, not the persistent sheet. Read it with `get_monster`.

The instance starts fresh: resources and item charges are full, temporary values and active conditions are cleared. The token keeps its position and appearance.

For custom stat blocks, attacks, Multiattack and row patches, read [custom monsters](references/custom-monsters.md) before writing a `custom` source or any `update_monster` patch.

## Revisions and operations

- Every write takes a fresh UUID v4 `operationId`. Repeating the same id with the same input is a safe retry. Changed input needs a new id.
- `create_monster` and `create_monster_for_token` take the latest `creationRevision`. "Monster creation context is stale" returns the current one; reload the context and resend.
- `update_monster`, `delete_monster` and `link_monster_to_token` take the sheet's current `monsterRevision` from `get_monster`.
- `expectedActorSheetId` is `null` for `create_monster_for_token` and `link_monster_to_token`, because both need an unlinked token. For `unlink_monster_from_token` it is the sheet id the token links to now. To swap a token's sheet, unlink first.
- On a stale revision or a `conflicted` operation, reload the monster and the token, then redo the change. Do not retry blind.
- `get_monster` returns a `statBlock` check against the installed entry. A `customized` or `unverified` status means the sheet differs from its source and is not repaired automatically; tell the DM before you edit it.

## Destructive work

Get a clear yes before `delete_monster`, `unlink_monster_from_token`, or an `update_monster` patch that contains `removeIds`.

- `delete_monster` only removes a sheet no token uses. If it returns `deleted: false`, report every entry in `blockingTokenReferences`, including archived scenes, and unlink those tokens before retrying.
- Unlinking a token removes its `entityInstance` sheet once no other token uses it, with that sheet's current hit points and conditions. A persistent sheet is never removed by an unlink.
- Delete and unlink never remove tokens, assets, Collection items or compendium content.

## Finish

Re-read with `get_monster` and check `sheet.name`, `sheet.lifecycle` and `tokenReferences`. After placing or linking, `tokenReferences` on the token's sheet names the scene and token, including tokens hidden from players. Report the campaign, each monster id with its lifecycle and current `monsterRevision`, the scene and token ids, each operation's final status, any blocking diagnostics or token references, and whether you changed a persistent source or a token's own sheet.
