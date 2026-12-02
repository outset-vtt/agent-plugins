---
name: manage-outset-characters
description: Create and manage player character and named NPC sheets in an Outset campaign through MCP. Use for "add an NPC", merchants, guards, quest givers, character sheets, sheet edits, owners, who controls a token, placing or moving a character token, and deleting a sheet. Not for unnamed or combat-only creatures (use manage-outset-monsters) or maps and props (use build-outset-scenes).
---

# Manage Outset characters

Create, edit, place and assign persistent character and NPC sheets in an Outset campaign. A persistent sheet keeps its hit points, inventory and notes between scenes and has at most one token in the whole campaign.

## Before you start

- Tools: `list_actor_campaigns`, `get_actor_authoring_context`, `list_campaign_actors`, `get_actor`, `create_actor`, `update_actor`, `delete_actor`, `place_actor_token`, `relocate_actor_token`, `link_actor_to_token`, `unlink_actor_from_token`, `get_actor_operation`, `set_actor_owners`, `get_control_assignments`, `set_scene_entity_controllers`.
- Scopes: reads need `actors:read`, writes need `actors:write`. Finding a stat block with `list_monster_compendium_entries` needs `monsters:read`. Reading token ids and positions with `get_scene` needs `scenes:read`.
- The caller must be a DM of the campaign. None of these tools spends credits.
- If the Outset tools are missing, read the `use-outset` skill.

## Choose the sheet

| Creature | What to create |
| --- | --- |
| Named NPC with a role (merchant, guard, innkeeper, priest) | `create_actor` with `kind: "npc"` and `draft.compendiumSource` set to the closest installed stat block. Good SRD starting points: Commoner, Guard, Noble, Bandit, Cultist, Priest, Mage, Knight, Spy, Scout, Tough. |
| Named NPC who acts like an adventurer | `kind: "npc"` with `draft.rules.actorType` set to a type whose `sheetKind` is `character`. |
| Player character | `kind: "character"`. Only types whose `sheetKind` is `character` are accepted. |
| Existing NPC that has no rules | `update_actor` with `patch.compendiumSource`. Its name, notes, inventory, owners and token are kept. |
| Unnamed crowd or combat-only creature | A monster token. Use the `manage-outset-monsters` skill. |

The draft has no field for class levels, subclass, class features or spells, and `className` is a display label. These tools set identity, ability scores, hit points, inventory, notes and hand-written abilities. When the user wants a full class build at a given level, ask them to build or level the character in the Outset app, then use these tools for owners, inventory, notes and the token.

## Create and place a named NPC

1. `list_actor_campaigns` returns each `campaignId`.
2. `get_actor_authoring_context` returns `members` (use `memberId` for owners), `scenes` (use `sceneId`), and `rules.systemId` with `rules.actorTypes`.
3. `list_monster_compendium_entries` pages installed stat blocks. Keep the entry's `packId` and pass its `id` as `entryId`.
4. Create the sheet. `actorId` is an id you choose and keep; it must be new in the campaign.

```json
{
  "campaignId": "c_4f1d2a",
  "actorId": "npc-branna-fen",
  "draft": {
    "kind": "npc",
    "name": "Branna Fen",
    "race": "Dwarf",
    "className": "Provisioner",
    "compendiumSource": { "packId": "dnd-srd-5-2-1-monsters", "entryId": "noble" },
    "notes": [
      { "id": "shop", "title": "Shop", "body": "Sells rope, lanterns and rations.", "visibility": "dm" }
    ],
    "inventory": [
      { "id": "rope", "name": "Hempen rope", "category": "gear", "quantity": 2, "actions": [] }
    ]
  }
}
```

With `compendiumSource`, omit `rules`, `fields`, `resources` and `abilities`; the stat block supplies them and the server rejects the draft if any is present. Only an NPC can use it.

5. Place the token with `place_actor_token`. `entityId` is a new token id you choose, and `horizontalPosition` is world `[x, z]`.

```json
{
  "campaignId": "c_4f1d2a",
  "actorId": "npc-branna-fen",
  "sceneId": "scene-market",
  "entityId": "token-branna-fen",
  "operationId": "7b0f6c1e-2a4d-4c8e-9f31-5d2e8a6b9c10",
  "horizontalPosition": [12, -4],
  "altitude": 0
}
```

6. Poll `get_actor_operation` with `campaignId` and `operationId` until `status` is `completed` or `failed`. `pending` is not done. A `failed` operation carries `error`.
7. Call `get_actor` again. Placing changed the sheet, so the earlier `actorRevision` is stale.

Read [sheet drafts](references/sheet-drafts.md) before writing `rules`, `fields`, `resources`, `abilities`, `inventory`, `notes` or `tokenDefaults`, or before saving a reusable campaign item. Read [tokens and control](references/tokens-and-control.md) before linking to an existing token, relocating, moving a sheet between scenes, or changing who controls a token.

## Edit a sheet

- `update_actor` takes `expectedRevision` (the `actorRevision` from your last read) and a `patch`.
- `fields`, `resources`, `abilities`, `inventory` and `notes` each replace the whole list. Send every row you want to keep, copied from `get_actor`, or the missing rows are deleted. This matters most on a player's character.
- `race`, `className` and `avatarImageDataUrl` accept `null` to clear.
- Values the rules calculate are rejected. Change rules values through `patch.rules`.
- A note without `visibility` is visible to the sheet's owners. Set `"visibility": "dm"` on anything players must not read.

## Owners and controllers

- Owners belong to the sheet. Once a token is linked to a sheet, players control it through sheet ownership, and DMs always can. Set them with `set_actor_owners`; `ownerMemberIds` replaces the whole list. A new sheet with no `ownerMemberIds` is owned by the calling DM.
- Controllers belong to one unlinked token in one scene. Set them with `set_scene_entity_controllers`. The server refuses this on a linked token, and linking a token clears its controllers.
- `get_control_assignments` lists every creature token in a scene with `source` `actorOwners` or `manual` and its `memberIds`.

## Revisions and operations

- `create_actor` is keyed by `actorId`. Repeating the same `actorId` with the same draft returns the existing sheet. A different draft under a used `actorId` is refused.
- `update_actor`, `delete_actor` and `set_actor_owners` take `expectedRevision`. `relocate_actor_token`, `link_actor_to_token` and `unlink_actor_from_token` take `expectedActorRevision`. Both mean the current `actorRevision`.
- "Actor revision is stale" means the sheet changed. Call `get_actor`, redo the change on the new sheet, and send the new revision.
- Token tools take a fresh UUID v4 `operationId`. Repeating the same id with the same input is a safe retry. Changed input needs a new id.

## Delete safely

`delete_actor` cannot be undone and removes the sheet's inventory and notes. Show the user the sheet name, kind and owners and get a clear yes first. A placed sheet cannot be deleted: run `unlink_actor_from_token`, poll it to `completed`, re-read the revision, then delete. Unlinking leaves the token in the scene without a sheet.

## Finish

Re-read with `get_actor` (and `get_control_assignments` when control changed). Check the name, `kind`, `ownerMemberIds`, that `rules` is present when a stat block was expected, and that `token.placement` names the intended `sceneId` and `entityId`. Report the campaign, actor id, sheet kind, the stat block used, owners by display name, the token's scene, each operation's final status, and anything left for the user to finish in the app, such as class levels.
