---
name: prepare-outset-adventures
description: Turn an adventure (a PDF, notes or an idea) into a prepared Outset campaign with readable adventure documents, scenes, NPCs, monsters, private GM notes, encounters and briefings. Use for "prep this adventure", "set up my module", "import this one-shot", "get session 1 ready". Not for changing one scene or its map, which build-outset-scenes owns.
---

# Prepare Outset adventures

Prepare the adventure a DM gives you in one of their Outset campaigns: write the adventure documents, propose scenes and creatures, get the DM's approval for the setup and its cost, apply it, and hand detailed work to sibling skills.

## Before you start

- Tools: `list_campaign_scenes`, `get_adventure_authoring_context`, `get_authoring_payload_schema`, `preview_adventure_package`, `apply_adventure_package`, `get_adventure_package_operation`, `validate_adventure_scene`, the `*_adventure_compendium_*` document tools, `get_campaign_briefings` and `set_campaign_briefing`.
- Scopes: `compendiums:read` and `compendiums:write` for documents. Package preview needs `scenes:write`, `monsters:read`, `gm-notes:read`, `gm-notes:write`, `traps:read` and `loot:read`. Apply adds `monsters:write`, `traps:write` and `loot:write`, plus `assets:generate` when the estimate is above zero. Reads need `scenes:read`.
- The user must be a DM in the campaign.
- If the Outset tools are missing, read the `use-outset` skill.

## Keep the source private

A purchased adventure belongs to its publisher. Use it only inside the DM's own campaign.

- Create documents holding source text with `audience: "dmOnly"`. Share only a primer written for players, and only when the DM asks.
- Do not publish a campaign or scene prepared from someone else's adventure to the Marketplace. Adventure products carry their documents and notes to every buyer.
- Put source ids, labels and hashes in note `provenance`, never adventure text.

## Workflow

1. **Read the whole source.** List scenes, keyed areas, named NPCs, monsters, traps, treasure, handouts and state to track (clocks, quests). Note party size and level.
2. **Load the campaign.** Call `list_campaign_scenes` for the `campaignId` and existing scenes, then `get_adventure_authoring_context` for members and Collection items. Page `list_scene_build_inputs` for maps, models and terrain the DM already owns, and `list_monster_compendium_entries` for the `packId` and `entryId` of every creature. Call `list_adventure_compendium_documents` so you replace existing documents instead of duplicating them.
3. **Write the preparation plan** (next section). Change nothing before the DM approves it.
4. **Create the documents.** Read [adventure documents](references/adventure-documents.md) for the Markdown format, then call `create_adventure_compendium_document`. Documents cost no credits.
5. **Preview the scene package.** Read [adventure packages](references/adventure-packages.md) for the structure and worked examples, load the `adventurePackage` contract with `get_authoring_payload_schema`, and call `preview_adventure_package`. Preview changes nothing in play.
6. **Show the preview and get the credit ceiling approved.** Show each scene's diff and warnings, every generation prompt, and `estimate` (1 credit is 1,000,000 credit micros). Propose `estimate.reservationCreditMicros` as the ceiling.
7. **Apply and poll.** Call `apply_adventure_package` with the approved `previewHash` and ceiling. While the operation is `pending`, wait for its scene builds, then call apply again with the same arguments to continue. Stop at `completed`. For `failed`, see Recover from failures.
8. **Add keyed content.** Notes, traps, loot and portals name a concrete `sceneId`, so they go in a second package, or through the sibling skills, once the scenes exist.
9. **Set briefings** if the DM supplied videos.
10. **Validate and report.** See Finish.

## The preparation plan

Show this before any write:

| Section | Contents |
| --- | --- |
| Documents | Each document's title and audience |
| Scenes | Name, new or existing, and map source: an owned map, the DM's upload, generated terrain or a modular kit |
| Creatures | Each named NPC and monster, its stat block entry, count and scene. Flag creatures with no matching entry |
| Reused and generated | Collection items placed as they are; every asset to generate, with its prompt |
| Keyed content | Private GM notes, traps, loot, encounters and trackers per scene |
| Cost | Which steps are paid. The exact estimate comes with the package preview |

Make low-risk creative choices yourself. Ask when a choice changes cost, the campaign used, or what players can see.

## Which tool or skill owns each part

| Part | Use |
| --- | --- |
| Readable adventure text, player primer, monster cards | Documents (this skill) |
| Several scenes with tokens and encounters in one approval | Adventure package (this skill) |
| One scene's map, grid, terrain, props, lighting | `build-outset-scenes` |
| Custom or edited monster sheets | `manage-outset-monsters` |
| Named NPC and character sheets beyond a stat block | `manage-outset-characters` |
| Private GM notes, traps, loot, doors, portals | `add-outset-traps-loot-and-doors` |
| Encounter scripts, roll tables, macros, sound cues | `script-outset-encounters` |
| Quests, clocks and campaign flags | `track-outset-campaign-state` |
| Models, images, Handouts and audio made outside a scene build | `generate-outset-assets` |

Give every named NPC a persistent NPC sheet (a package `actorDefinitions` entry with `draft.compendiumSource`) so the DM can roll for them. Unnamed combatants are monster placements.

## Worked example: the adventure document

```json
{
  "campaignId": "camp_8f2c",
  "operationId": "3d6f0a52-7c1e-4b8a-9f43-2a1b5c7d9e10",
  "fileName": "the-salt-cellars.md",
  "markdown": "# The Salt Cellars\n\nFor four level 2 characters.\n\n## 1. Flooded stair\n\n:::read-aloud\nCold water laps the fourth step.\n:::\n",
  "access": { "audience": "dmOnly", "selectedMemberIds": [] }
}
```

The result's `id` equals `operationId`. Keep it and `updatedAt` for a later replacement.

## Briefings

A briefing is a short video only DMs can watch: one campaign overview and one per scene. Set one only when the DM gives you a video (MP4 with H.264 and AAC, or WebM; up to 5 minutes, 50 MiB, 1920x1080).

1. Upload it as a personal Handout with `prepare_creator_asset_upload`, using a `handout` target with `playback: "once"`.
2. Call `get_campaign_briefings`. If the target already has a briefing, note its revision.
3. Call `set_campaign_briefing` with `target` (`{"kind":"campaign"}` or `{"kind":"scene","sceneId":"..."}`) and a `briefing` with `title`, optional `summary`, and `source` holding the Handout's `libraryItemId` and `libraryRevisionId`. Pass `expectedRevision` when a briefing exists. Omit `source` to keep the current video. `briefing: null` removes the briefing.

## Recover from failures

- **Preview reports `readiness.ready: false`.** Fix each diagnostic. A changed package needs a new `packageId`, and each changed scene build a new `submissionId`; reusing either with different input is a conflict.
- **Apply rejects the ceiling.** It is below `estimate.reservationCreditMicros`. Ask the DM; do not raise it yourself.
- **Operation `failed`.** Read `error` and the failed item. Completed items are kept. Fix the cause and call apply again with the same arguments.
- **Document changed since you read it.** Reload it with `get_adventure_compendium_document` and redo the replacement on the current source. Do not create a second copy.

## Finish

Verify by reading back:

- `get_adventure_package_operation` shows `completed` for every package.
- `validate_adventure_scene` returns `ready: true` for each scene, or each diagnostic is fixed or explained.
- `list_adventure_compendium_documents` shows each document with the intended audience.
- `get_campaign_briefings` shows any briefing you set.

Report to the DM: the campaign; each scene and its `sceneId`; documents and audiences; NPCs and monsters placed; counts of notes, traps, loot and encounters; credits spent against the approved ceiling; and anything from the source you could not represent, with the reason.
