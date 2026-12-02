# Adventure documents

## Contents

- [What a document is](#what-a-document-is)
- [Which documents to write](#which-documents-to-write)
- [Markdown format](#markdown-format)
- [Semantic containers](#semantic-containers)
- [Monster fences](#monster-fences)
- [Access](#access)
- [Tools and call order](#tools-and-call-order)
- [Install or place a monster from a document](#install-or-place-a-monster-from-a-document)
- [Failures](#failures)

## What a document is

An adventure document is one Markdown file stored in a campaign. Outset shows it in the campaign's Compendium reader with a table of contents, search and monster cards. A campaign holds a flat list of documents. Each document has one audience for the whole file. The server keeps only the current source, with no version history.

## Which documents to write

| Document | Audience | Holds |
| --- | --- | --- |
| The adventure | `dmOnly` | Overview, background, keyed areas, read-aloud text, encounters, treasure, monster cards |
| Player primer (optional) | `everyone` | Hook, common knowledge, rumors, leads. Only text players are meant to read |

A document has no private blocks. Anything players must not read goes in a `dmOnly` document. State party size, level and rules in the adventure's overview.

The document is the readable book. Text the DM needs at one spot on the map (a room's read-aloud, its secrets and checks) also goes in that room's private GM note; see `add-outset-traps-loot-and-doors`.

## Markdown format

- **Title:** the first H1 is the display title. Without one, the file name minus `.md` or `.markdown` is used.
- **Sections:** each H2 starts one section. The reader loads and searches one section at a time, so use one H2 per chapter or keyed area. Text before the first H2 becomes a section named Overview. A file with no H2 is one section.
- **Table of contents:** built from H2 and H3 headings.
- **Search:** one record per H2 section. Every search word must occur in the same section, so keep a room's names and clues under its own H2.
- **Supported syntax:** CommonMark plus GitHub tables, strikethrough and task lists: headings, paragraphs, emphasis, lists, links, block quotes, tables, thematic breaks, images, inline code and fenced code.
- **Not supported:** YAML frontmatter, variables, relative file links, data URLs, plain HTTP URLs.
- **Links and images:** HTTPS or `asset://<asset-id>/<file-key>` for a campaign asset. Any other URL is dropped and only its text or alt text remains.
- **Size:** 2 MB of Markdown at most. `fileName` is at most 240 characters.

## Semantic containers

Six containers mark special blocks. Open with three colons and the name on its own line, close with three colons on its own line.

```markdown
:::read-aloud
Cold water laps the fourth step. Something pale drifts below the surface.
:::
```

| Container | Use for |
| --- | --- |
| `read-aloud` | Text the DM reads to players |
| `mechanics` | Checks, DCs, saves, timing |
| `encounter` | Who is here, tactics, morale |
| `treasure` | Rewards and conditions |
| `figure` | An image with its caption |
| `aside` | Sidebars and DM advice |

A container holds ordinary Markdown, tables, images and monster fences. Containers cannot nest. A nested or unclosed container fails the whole create or replace, and the stored document stays as it was.

## Monster fences

A fenced code block with the info string `vtt` renders a monster card. A DM can add that monster to the campaign or place it on the map from the card.

````markdown
```vtt
type: monster
key: drowned-warden
name: Drowned Warden
packId: <packId of the entry in list_monster_compendium_entries>
entryId: <id of that entry>
description: A salt-caked sentinel that guards the lower stair.
```
````

| Field | Required | Notes |
| --- | --- | --- |
| `type` | yes | Always `monster` |
| `key` | yes | Your stable key, unique in the document. It is the `monsterKey` the tools take |
| `packId` | yes | An installed monster pack in this campaign |
| `entryId` | yes | The `id` of the stat block entry in that pack |
| `name` | no | Display name for a renamed creature |
| `description` | no | One or two lines for the card |
| `image` | no | HTTPS or `asset://` URL |

Only monsters have fences. Describe items, traps, roll tables and Handouts in prose.

A bad fence (unknown field, invalid YAML, missing `key`, `packId` or `entryId`, duplicate `key`, bad image URL) does not fail the save. It renders as an error card with its actions disabled, so check for it after saving (see step 4 below).

Replacing a document with the same fence `key` only updates the card. Monsters already installed or placed from it keep their earlier snapshot.

## Access

`access` is `{ "audience": ..., "selectedMemberIds": [...] }`.

| `audience` | Who reads it | `selectedMemberIds` |
| --- | --- | --- |
| `dmOnly` | Campaign DMs | `[]` |
| `everyone` | Every campaign member | `[]` |
| `selectedMembers` | DMs and the listed players | At least one id from `list_adventure_compendium_members` |

DMs always read and manage every document. A player who lacks access cannot see that the document exists. Players can never download the Markdown source.

## Tools and call order

| Job | Tool |
| --- | --- |
| Find campaigns and your role | `list_adventure_compendium_campaigns` |
| List documents, audiences and `updatedAt` | `list_adventure_compendium_documents` |
| Table of contents, section ids, `updatedAt` | `get_adventure_compendium_document` |
| Read one compiled section | `get_adventure_compendium_section` |
| Read the full Markdown (DM) | `get_adventure_compendium_source` |
| New document | `create_adventure_compendium_document` |
| Change text | `replace_adventure_compendium_document` |
| Change audience only | `update_adventure_compendium_access` |
| Member ids for `selectedMembers` | `list_adventure_compendium_members` |
| Remove a document | `delete_adventure_compendium_document` |

**Create.** Use create only for a document that does not exist yet.

1. Call `list_adventure_compendium_documents` and confirm no document with that title or file name exists.
2. Generate a UUID v4 `operationId`. It becomes the document id, so repeating the identical call after a timeout returns the same document. The same id with different content is a conflict.
3. Call `create_adventure_compendium_document` with `campaignId`, `operationId`, `fileName`, `markdown` and `access`.
4. Call `get_adventure_compendium_document`. Check the `toc` lists the sections you expect, then load each section that has a monster fence with `get_adventure_compendium_section` and confirm no block reports an error.

**Replace.** Replacement swaps the whole file.

1. Call `get_adventure_compendium_document` for the current `updatedAt` and `get_adventure_compendium_source` for the current Markdown.
2. Edit that Markdown. Keep fence keys stable.
3. Call `replace_adventure_compendium_document` with `documentId`, `expectedUpdatedAt`, `fileName` and the full `markdown`. Omit `access` to keep the current audience.

```json
{
  "campaignId": "camp_8f2c",
  "documentId": "3d6f0a52-7c1e-4b8a-9f43-2a1b5c7d9e10",
  "expectedUpdatedAt": "2026-12-02T15:04:05.000Z",
  "fileName": "the-salt-cellars.md",
  "markdown": "# The Salt Cellars\n\n## 1. Flooded stair\n\nRevised text.\n"
}
```

**Change audience.** Call `update_adventure_compendium_access` with the current `expectedUpdatedAt` and the complete new `access`.

**Delete.** Call `delete_adventure_compendium_document` only when the DM asks to delete that document. It needs the current `expectedUpdatedAt`. Installed monsters and placed tokens stay.

## Install or place a monster from a document

Both tools read one fence by `documentId` and `monsterKey`.

- `install_adventure_compendium_monster` creates one persistent campaign monster from the fence. Calling it again for the same document and key returns the same monster. Needs `compendiums:read`, `monsters:read` and `monsters:write`.
- `place_adventure_compendium_monster` puts a new token with its own sheet in a scene. It needs a fresh UUID `operationId`, the `sceneId`, and `horizontalPosition` as world `[x, z]`. `altitude` is height above the ground under the creature and defaults to 0. It also needs `scenes:write`. Check the returned placement `status`; `queued` and `running` are not finished, so poll `get_monster_operation` with the same `operationId` until `succeeded`, `failed` or `conflicted`.

```json
{
  "campaignId": "camp_8f2c",
  "documentId": "3d6f0a52-7c1e-4b8a-9f43-2a1b5c7d9e10",
  "monsterKey": "drowned-warden",
  "operationId": "b1e2c3d4-5f60-4a7b-8c9d-0e1f2a3b4c5d",
  "sceneId": "flooded-cellar-1a2b3c4d",
  "horizontalPosition": [6, 4]
}
```

To place a full roster while preparing, use `monsterPlacements` in an adventure package instead.

## Failures

| Response | Cause | Do |
| --- | --- | --- |
| Bad request naming a directive | Nested or unclosed container | Fix the Markdown and send again with the same ids |
| "Markdown files must be 2 MB or smaller" | File too large | Split into several documents by chapter |
| "This compendium document changed" | `expectedUpdatedAt` is stale | Reload document and source, reapply your edit |
| "This compendium creation identity is already in use" | `operationId` reused with different content | Replace the existing document, or use a new UUID for a truly new one |
| "Choose at least one player for selected access" | `selectedMembers` with no ids | List members and pass their ids |
| "This monster block is not actionable" | No fence has that `monsterKey`, or the fence has an error | Fix the fence and replace the document |
| Install or place fails after the fence is found | The fence's `packId` or `entryId` is not installed in this campaign | Copy `packId` and the entry `id` from `list_monster_compendium_entries`, or have the DM install that rules content (see `use-outset-marketplace`) |
