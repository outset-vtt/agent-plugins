---
name: manage-outset-monsters
description: Manage monster sheets and monster tokens in an Outset campaign. Use for "add goblins to the scene", placing compendium monsters, reusable or custom monsters, stat block edits, and linking or unlinking a sheet and a token. Not for named NPCs or player characters (manage-outset-characters), maps and props (build-outset-scenes), or importable homebrew rules content (author-outset-compendium).
---

# Manage Outset monsters

Create, place, edit, link and delete monster sheets in an Outset campaign. Every monster token fights from its own sheet, so damage to one goblin never touches another.

## Before you start

- Tools: `list_monster_campaigns`, `get_monster_authoring_context`, `get_authoring_payload_schema`, `list_monster_compendium_entries`, `get_monster_compendium_entry`, `list_campaign_monsters`, `get_monster`, `create_monster`, `update_monster`, `delete_monster`, `create_monster_for_token`, `link_monster_to_token`, `unlink_monster_from_token`, `get_monster_operation`, `place_compendium_monsters`.
- Scopes: reads need `monsters:read`. Writes need `monsters:read` and `monsters:write`. `place_compendium_monsters` also needs `scenes:write`. Finding scenes and tokens with `list_campaign_scenes` and `get_scene` needs `scenes:read`.
- The user must be a DM of the campaign (`role` is `dm` in `list_campaign_scenes`). None of these tools spends credits.
- If the Outset tools are missing, read the `use-outset` skill.

Start with `list_monster_campaigns`, then `get_monster_authoring_context`. Keep its `creationRevision` and `diagnostics`. A diagnostic with `blocking: true` stops creation until the DM fixes the campaign's rules; existing monsters stay editable.

Resolve ids, never guess them from names:

- Scene: `list_campaign_scenes`.
- Token: `get_scene`. A monster token is an entity with `kind: "monster"`; it is unlinked when it has no `actorSheetId`. The same read gives positions of doors and props and the grid's `gridLineSpacing`.
- Compendium entry: page `list_monster_compendium_entries` (`limit` up to 100, sorted by name, no name search) until you find the name. Keep its `packId` and `id`.

## Two kinds of sheet

- `persistent`: a reusable sheet to copy from, never a token's live state.
- `entityInstance`: the sheet of one token. Combat changes land here. Later edits to the persistent source do not reach it.

## Which tool

| Job | Tool |
| --- | --- |
| Put compendium monsters on a scene as new tokens | `place_compendium_monsters` |
| Give one existing unlinked monster token its own new sheet | `create_monster_for_token` |
| Make a reusable sheet from a compendium entry or a custom draft | `create_monster` |
| Give an existing unlinked monster token a copy of a reusable sheet | `link_monster_to_token` |
| Change a sheet | `update_monster` |
| Take the sheet off a token | `unlink_monster_from_token` |
| Remove a sheet | `delete_monster` |

Only `place_compendium_monsters` creates tokens. Other monster tokens come from a scene build (see `build-outset-scenes`). A homebrew monster to reuse across campaigns or share is rules content the DM imports: write it with `author-outset-compendium`.

## Place compendium monsters on a scene

`place_compendium_monsters` creates up to 250 tokens in one call, each with its own `entityInstance` sheet built from the compendium entry.

```json
{
  "campaignId": "<campaignId>",
  "sceneId": "<sceneId>",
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
      "stableSrdId": "goblin-warrior",
      "horizontalPosition": [8, 10],
      "name": "Goblin 2"
    }
  ]
}
```

- Send the entry's `packId` and its `id` as `entryId`, or for an SRD monster the `id` alone as `stableSrdId`. Never both forms in one placement.
- `entityId` is a new token id you choose. It fails if the scene already has that id. Each placement needs its own UUID v4 `operationId`.
- `horizontalPosition` is world `[x, z]` of the token's footprint origin. `altitude` defaults to 0, on the ground. To place "near the door", read the door's position from `get_scene` and space tokens at least one `gridLineSpacing` apart, more for Large creatures.
- `collectionItemId` swaps in the look of a monster Collection item the caller owns (`list_scene_build_inputs` with `kind: "monster"`). Stats still come from the compendium entry.
- `visibility` hides a token from players. It needs `audience`, `selectedMemberIds`, `gmPresentation` and `playerMechanics`; a hidden ambusher uses `audience: "gmOnly"`, an empty `selectedMemberIds`, `gmPresentation: "ghosted"` and a `concealmentReason` such as `secret`.
- The call is finished when it returns: each entry in `placements` has `status: "succeeded"` and the new `monsterId`. If the call errors, repeat it unchanged; finished placements return their saved result.

## Give an existing token a sheet

For one named monster on a token already in the scene, create the sheet on the token. Here, "Brakka the Ogre Chief" from the SRD Ogre.

1. `get_authoring_payload_schema` with `contract: "monsterCreateSource"`. The server validates `source` against it.
2. Resolve the scene, the unlinked monster token and the compendium entry as above.
3. `create_monster_for_token`:

```json
{
  "campaignId": "<campaignId>",
  "sceneId": "<sceneId>",
  "entityId": "<token entityId>",
  "operationId": "5b9e2d14-8a3c-4e7f-9c06-1d4a7b2e8f53",
  "expectedActorSheetId": null,
  "creationRevision": "<creationRevision from the context>",
  "source": {
    "kind": "compendium",
    "packId": "dnd-srd-5-2-1-monsters",
    "entryId": "ogre",
    "overrides": { "name": "Brakka the Ogre Chief" }
  }
}
```

4. If the returned `status` is `queued` or `running`, poll `get_monster_operation` with the same `operationId` until it is `succeeded`, `failed` or `conflicted`. A failure carries `error`.
5. The result's `monsterId` is the token's `entityInstance` sheet. Change hit points or add attacks with `update_monster` on it, using the `monsterRevision` from `get_monster`.

The token keeps its position, appearance and name.

**Reusable sheet instead.** When several tokens should share one stat block, call `create_monster` (same `source`, no scene, token or `expectedActorSheetId` fields), edit that `persistent` sheet, then call `link_monster_to_token` for each token with `expectedActorSheetId: null` and the sheet's `sheet.id` as `monsterId` and its current `monsterRevision`. Each link returns a new `monsterId`: the token's own `entityInstance`, a copy with full resources and charges and no conditions.

Read [custom monsters](references/custom-monsters.md) before writing a `custom` source or any `update_monster` patch. It has the draft fields, attacks, Multiattack and a worked patch that sets hit points and adds an attack.

## Revisions and operations

- Every write takes a fresh UUID v4 `operationId`. Repeating the same id with the same input is a safe retry. Changed input needs a new id.
- `create_monster` and `create_monster_for_token` take the latest `creationRevision`. "Monster creation context is stale" returns the current one; reload the context and resend with a new `operationId`.
- `update_monster`, `delete_monster` and `link_monster_to_token` take the sheet's current `monsterRevision` from `get_monster`.
- `expectedActorSheetId` is always `null` for `create_monster_for_token` and `link_monster_to_token`: both need an unlinked token. For `unlink_monster_from_token` it is the token's current `actorSheetId`. To swap a token's sheet, unlink first.
- On a stale revision or a `conflicted` operation, reload the monster and the token, then redo the change with a new `operationId`.
- `get_monster` returns `statBlock.status`, a comparison with the installed compendium entry. `customized` (abilities were edited; expected after your own edits) and `unverified` (matches no known version of the entry) are never repaired by the server. Report `unverified` to the DM and leave the stat block as it is.

## Destructive work

Get a clear yes before `delete_monster`, `unlink_monster_from_token`, or an `update_monster` patch that contains `removeIds`.

- `delete_monster` only removes a sheet no token uses. If it returns `deleted: false`, report every entry in `blockingTokenReferences`, including archived scenes, and unlink those tokens before retrying.
- Unlinking a token removes its `entityInstance` sheet once no other token uses it, with that sheet's current hit points and conditions. A persistent sheet is never removed by an unlink.
- Delete and unlink never remove tokens, assets or Collection items.

## Finish

**Verify.** Re-read with `get_monster` and check `sheet.name`, `sheet.lifecycle` and `tokenReferences`, which names each scene and token the sheet is on, hidden tokens included.

**Report.** Each monster's name, id and lifecycle, the scene and tokens it is on, each operation's final status, any blocking diagnostics or token references, and whether you changed a persistent source or one token's own sheet.
