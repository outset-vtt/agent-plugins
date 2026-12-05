---
name: manage-outset-characters
description: Create and manage player character and named NPC sheets in an Outset campaign. Use for "add an NPC", merchants, guards, "build a level 5 wizard", "level up", character sheets, sheet edits, owners, who controls a token, placing or moving a character token, and deleting a sheet. Not for unnamed or combat-only creatures (use manage-outset-monsters) or maps and props (use build-outset-scenes).
---

# Manage Outset characters

Create, edit, place and assign persistent character and NPC sheets in an Outset campaign. A persistent sheet keeps its hit points, inventory and notes between scenes and has at most one token.

## Before you start

- Tools: the actor tools named in this skill and `get_authoring_payload_schema`.
- Lookups: `list_actor_campaigns` for each `campaignId`; `get_actor_authoring_context` for `members` (match the player's `displayName`, use its `memberId`), `scenes` and `rules.actorTypes`.
- Scopes: reads need `actors:read`, writes need `actors:write`. Finding a stat block with `list_monster_compendium_entries` needs `monsters:read`. Reading token ids and prop positions with `get_scene` needs `scenes:read`.
- The user must be a DM of the campaign (`role` is `dm` in `list_campaign_scenes`).
- If the Outset tools are missing, read the `use-outset` skill.

## Choose the sheet

| Creature | What to create |
| --- | --- |
| Named NPC with a role (merchant, guard, innkeeper, priest) | `create_actor` with `kind: "npc"` and `draft.compendiumSource` set to the closest installed stat block. Good SRD starting points: Commoner, Guard, Noble, Bandit, Cultist, Priest, Mage, Knight. |
| Named NPC who acts like an adventurer | `kind: "npc"` with `draft.rules.actorType` set to a type whose `sheetKind` is `character`. |
| Player character with a class and level | `build_character`. See below. |
| Existing NPC that has no rules | `update_actor` with `patch.compendiumSource`. Its name, notes, inventory, owners and token are kept. |
| Unnamed crowd or combat-only creature | A monster token. Use the `manage-outset-monsters` skill. |

## Player characters and class levels

`build_character` creates a new player character of one class at level 1 to 20 with the app's own creation and Level Up rules: class features, spells and starting equipment.

1. Load the `characterBuild` contract with `get_authoring_payload_schema`.
2. Call `build_character` with `mode: "preview"`, a new `actorId` you choose, and a `build` holding what you know: `name`, `classId`, `level`, `speciesId`, `backgroundId`, `abilityScores`, and the player's `memberId` in `ownerMemberIds`. A variant the user named, such as Wood Elf for `speciesId: "elf"`, is a choice the result lists.
3. While `status` is `incomplete`, nothing is written, in either mode. Each entry of `missingChoices` and `invalidChoices` gives a `path` in `build`, a `count`, the `options` and a `message`. Put the picks at each `path` and preview again. Later levels are listed only once level 1 is complete.
4. Starting equipment options are labelled only "Option A" and so on; read each option's `contents`. For "give them a bow", pick an option whose `contents` has one, or add an `inventory` row with `update_actor` after creation.
5. At `valid`, show the user the sheet in `actor.sheet` and every choice you made for the player. Then send the same call with `mode: "apply"`; `created` means it was written.

Read [character builds](references/character-builds.md) for the build fields and an example.

`build_character` cannot level up an existing character or multiclass. Tell the user to use **Level Up** on the sheet in the Outset app. Do not rebuild and delete a character to fake a level-up: the old sheet's inventory, notes, hit points and token are lost. `create_actor` and `update_actor` cannot set a class, subclass, level, species or background; `className` and `race` are display labels. Never replace `abilities` on a sheet that has a class: that list holds its class features.

Homebrew species, backgrounds, feats and spells are rules content the DM imports; write it with `author-outset-compendium`.

## Create and place a named NPC

1. Find the stat block with `list_monster_compendium_entries` and `query` set to part of its name, such as `noble`. Keep the entry's `packId` and pass its `id` as `entryId`.
2. Create the sheet. `actorId` is an id you choose and keep; it must be new in the campaign.

```json
{
  "campaignId": "<campaignId>",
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

3. Place the token with `place_actor_token`. `entityId` is a new token id you choose. `horizontalPosition` is world `[x, z]`; for "behind the bar", read the prop's position from `get_scene` and offset from it.

```json
{
  "campaignId": "<campaignId>",
  "actorId": "npc-branna-fen",
  "sceneId": "<sceneId>",
  "entityId": "token-branna-fen",
  "operationId": "7b0f6c1e-2a4d-4c8e-9f31-5d2e8a6b9c10",
  "horizontalPosition": [12, -4],
  "altitude": 0
}
```

4. If the returned `status` is `pending`, poll `get_actor_operation` with `campaignId` and `operationId` until it is `completed` or `failed`. A `failed` operation carries `error`.
5. Call `get_actor` again. Placing changed the sheet, so the earlier `actorRevision` is stale.

Read [sheet drafts](references/sheet-drafts.md) before writing `rules`, `fields`, `resources`, `abilities`, `inventory`, `notes` or `tokenDefaults`, or a reusable campaign item. Read [tokens and control](references/tokens-and-control.md) before linking to an existing token, relocating, moving a sheet between scenes, or changing who controls a token.

## Edit a sheet

- `update_actor` takes `expectedRevision` (the `actorRevision` from your last read) and a `patch`.
- `fields`, `resources`, `abilities`, `inventory` and `notes` each replace the whole list. Send every row you want to keep, copied from `get_actor`, or the missing rows are deleted.
- Values the rules calculate are rejected. Change rules values through `patch.rules`.
- A note without `visibility` is saved as `owners`, which owners read. Use `dm` to hide a note from players.

## Owners and controllers

- Owners belong to the sheet: they edit it and control its token wherever it is placed; DMs always can. `set_actor_owners` replaces the whole `ownerMemberIds` list. A new sheet with no `ownerMemberIds` is owned by the calling DM.
- Controllers belong to one unlinked token in one scene: `set_scene_entity_controllers`. Linking a token clears them. `get_control_assignments` shows who controls each creature token.

## Revisions and operations

- `create_actor` and `build_character` apply are keyed by `actorId`: the same id and input returns the existing sheet; different input under a used id is refused.
- `expectedRevision` (`update_actor`, `delete_actor`, `set_actor_owners`) and `expectedActorRevision` (`relocate_actor_token`, `link_actor_to_token`, `unlink_actor_from_token`) both mean the current `actorRevision`.
- "Actor revision is stale" means the sheet changed. Call `get_actor` and redo the change on the new revision.
- Token tools take a fresh UUID `operationId`. The same id with the same input is a safe retry; changed input needs a new id.

## Delete safely

`delete_actor` cannot be undone and removes the sheet's inventory and notes. Show the user the sheet name, kind and owners and get a clear yes first. A placed sheet must first be unlinked with `unlink_actor_from_token` (poll it to `completed`, re-read the revision); the token stays in the scene without a sheet.

## Finish

**Verify.** Re-read with `get_actor` (and `get_control_assignments` when control changed). Check the name, `kind`, `ownerMemberIds`, `rules`, and that `token.placement` names the intended `sceneId` and `entityId`.

**Report.** The campaign, actor id, sheet kind, the stat block or the class and level used, choices you made for the player, owners by display name, the token's scene, each operation's final status, and anything left for the user to do in the app.
