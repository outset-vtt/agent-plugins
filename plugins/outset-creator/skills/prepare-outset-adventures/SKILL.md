---
name: prepare-outset-adventures
description: Turn an adventure (a PDF, notes or an idea) into a prepared Outset campaign with readable adventure documents, scenes, NPCs, monsters, private GM notes, encounters and briefings. Use for "prep this adventure", "set up my module", "import this one-shot", "get session 1 ready". Not for changing one scene or its map (build-outset-scenes) or writing homebrew rules content (author-outset-compendium).
---

# Prepare Outset adventures

Prepare the adventure a DM gives you in one of their Outset campaigns: write the adventure documents, propose scenes and creatures, get the DM's approval for the setup and its cost, apply it, and hand detailed work to sibling skills.

## Before you start

- Tools: `list_campaign_scenes`, `get_adventure_authoring_context`, `list_scene_build_inputs`, `list_monster_compendium_entries`, `get_authoring_payload_schema`, `preview_adventure_package`, `apply_adventure_package`, `get_adventure_package_operation`, `validate_adventure_scene`, and the `*_adventure_compendium_*` document tools.
- Scopes: `compendiums:read` and `compendiums:write` for documents. Package preview needs `scenes:write`, `monsters:read`, `gm-notes:read`, `gm-notes:write`, `traps:read` and `loot:read`. Apply adds `monsters:write`, `traps:write` and `loot:write`, plus `assets:generate` when the approved ceiling is above zero. Reads need `scenes:read`. A briefing upload needs `assets:write`.
- The user must be a DM of the campaign (`role` is `dm` in `list_campaign_scenes`).
- If the Outset tools are missing, read the `use-outset` skill.

## Keep the source private

A purchased adventure belongs to its publisher.

- Create documents holding source text with the `dmOnly` audience. Share only a primer written for players, and only when the DM asks.
- Do not publish a campaign or scene prepared from someone else's adventure to the Marketplace. Adventure products carry their documents and notes to every buyer.

## Workflow

1. **Read the whole source.** List locations, keyed areas, named NPCs, monsters, traps, treasure, random tables, handouts and state to track (clocks, quests). Note party size and level. Rooms that share a map are keyed areas of one scene, not separate scenes.
2. **Load the campaign.** Call `list_campaign_scenes` for the `campaignId` and existing scenes, then `get_adventure_authoring_context` for members (`memberId`) and Collection items. Page `list_scene_build_inputs` (`kind`, `query`, `modularOnly`) for maps, models and terrain kit pieces the campaign already has. Find each creature with `list_monster_compendium_entries` and `query` set to part of its name; keep its `packId` and its `id`, which is the `entryId` other tools ask for. Call `list_adventure_compendium_documents` so you replace existing documents instead of duplicating.
3. **Write the preparation plan** (next section). Change nothing before the DM approves it.
4. **Create the documents.** Read [adventure documents](references/adventure-documents.md) for the Markdown format, then call `create_adventure_compendium_document`. Documents cost no credits.
5. **Preview the package.** One package builds the scenes and fills them: creatures, encounters, GM notes, traps, loot and portals name a new scene by its `sceneBuildKey`. Read [adventure packages](references/adventure-packages.md) for the structure and a worked example, load the `adventurePackage` contract with `get_authoring_payload_schema`, and call `preview_adventure_package`. Preview changes nothing in play.
6. **Show the preview and get the credit ceiling approved.** Show each scene's diff and warnings, every generation prompt, and `estimate` (1 credit is 1,000,000 credit micros). Propose `estimate.reservationCreditMicros` as the ceiling. A package with no generated asset estimates 0; when the DM asked for nothing paid, confirm that before going on.
7. **Apply and poll.** Call `apply_adventure_package` with `campaignId`, `packageId`, the approved `previewHash` and the ceiling as `maxEstimatedCreditMicros`. While the result is `pending`, poll `get_scene_build_summary` with each `sceneBuilds[].buildId` until it is `completed`, then call apply again with the same arguments to resume. Stop at `completed`; [preview and apply](references/preview-and-apply.md) has each status. A failed step returns an error; see below.
8. **Add what needs existing ids.** Terrain interactions, a trap attached to a host entity in a new scene, and note anchors or loot access that name an entity take literal ids. Add them with the sibling skills once the scenes exist.
9. **Set briefings** if the DM supplied videos; read [briefings](references/briefings.md).
10. **Validate and report.** See Finish.

## The preparation plan

Show this before any write:

| Section | Contents |
| --- | --- |
| Documents | Each document's title and audience |
| Scenes | Name, new or existing, and map source: a map in the Collection, the DM's upload, an installed terrain kit, or generated terrain |
| Creatures | Each named NPC and monster, its stat block entry, count and scene. Flag creatures with no matching entry |
| Reused and generated | Collection items placed as they are; every asset to generate, with its prompt |
| Keyed content | Private GM notes, traps, loot, encounters, roll tables and trackers per scene |
| Cost | Which steps are paid, or "no credits" when nothing is generated. The exact estimate comes with the package preview |

Make low-risk creative choices yourself. Ask when a choice changes cost, the campaign used, or what players can see. When the DM rules out paid work and no owned map or kit fits a scene, offer the choices in the plan (upload a map, build on the bare ground, allow generation) instead of generating.

## Which skill owns each part

Documents and the adventure package are this skill's. Read the named skill for the fields of each part, whether you put it in a package or call that skill's tools.

| Part | Skill |
| --- | --- |
| One scene's map, grid, terrain, props, lighting | `build-outset-scenes` |
| Custom or edited monster sheets | `manage-outset-monsters` |
| Named NPC and character sheets beyond a stat block | `manage-outset-characters` |
| Private GM notes, traps, loot, doors, portals | `add-outset-traps-loot-and-doors` |
| Encounter presets and scripts, roll tables, macros, sound cues | `script-outset-encounters` |
| Quests, clocks and campaign flags | `track-outset-campaign-state` |
| Models, images, Handouts and audio made outside a scene build | `generate-outset-assets` |

Give every named NPC a persistent NPC sheet (a package `actorDefinitions` entry whose `draft.compendiumSource` names the closest stat block) so the DM can roll for them. Unnamed combatants are `monsterPlacements`.

## Worked example: the adventure document

```json
{
  "campaignId": "<campaignId>",
  "operationId": "3d6f0a52-7c1e-4b8a-9f43-2a1b5c7d9e10",
  "fileName": "the-salt-cellars.md",
  "markdown": "# The Salt Cellars\n\nFor four level 2 characters.\n\n## 1. Flooded stair\n\n:::read-aloud\nCold water laps the fourth step.\n:::\n",
  "access": { "audience": "dmOnly", "selectedMemberIds": [] }
}
```

The result's `id` equals `operationId`. Keep it and `updatedAt` for a later replacement.

## Recover from failures

- **Preview reports `readiness.ready` false.** Fix each diagnostic. A changed package needs a new `packageId`, and each changed scene build a new `submissionId`; reusing either with different input is a conflict.
- **Apply rejects the ceiling.** It is below `estimate.reservationCreditMicros`. Ask the DM; do not raise it yourself.
- **Apply returns an error.** Call `get_adventure_package_operation`: `status` is `failed`, with `error` and one failed entry in `items`. Completed items are kept. Fix the cause and call apply again with the same arguments. If the cause is in the package itself (a scene changed since the preview, a wrong id), build a new package with a new `packageId` that holds only the items not yet completed.
- **Document changed since you read it.** Reload it and redo the replacement on the current source. Do not create a second copy.

## Finish

**Verify.** Read back:

- `get_adventure_package_operation` shows `completed` for every package.
- `validate_adventure_scene` returns `ready: true` for each scene, or each diagnostic is fixed or explained.
- `list_adventure_compendium_documents` shows each document with the intended audience.
- `get_campaign_briefings` shows any briefing you set.

**Report.** The campaign; each scene and its `sceneId`; documents and audiences; NPCs and monsters placed; counts of notes, traps, loot and encounters; credits against the approved ceiling; each encounter draft (not started; see `script-outset-encounters`); and anything from the source you could not represent, with the reason.
