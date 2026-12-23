---
name: prepare-outset-adventures
description: Start an adventure from a blank page, idea, drawing or notes, revise or critique a scene, or prepare a supplied module in an Outset campaign. Use for creative starts, one-shots and session prep. Not for building a single map or authoring homebrew rules.
---

# Prepare Outset adventures

For a creative start, revision or critique, use [start an adventure](references/adventure-kickoff.md). For [combat pacing](references/combat-pacing.md), trace likely player routes. Use `generate-outset-assets` for creature designs and `build-outset-scenes` for maps. Only campaign prep needs campaign tools. A supplied module and named campaign go straight to the workflow below.

When writing or adapting adventure documents and GM notes, [give context before shorthand](references/adventure-kickoff.md#give-context-before-shorthand). Preserve the source’s facts, mechanics and secrets. For Locations, [rehearse from the map alone](references/location-notes.md).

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
2. **Load the campaign.** Call `list_campaign_scenes` for the `campaignId` and existing scenes, then `get_adventure_authoring_context` for members (`memberId`) and Collection items. Page `list_scene_build_inputs` (`kind`, `query`, `modularOnly`) for maps, models and terrain kit pieces the campaign already has. Find each creature with `list_monster_compendium_entries` and `query` set to part of its name; keep its `packId`, and its `id` as `entryId`. Call `list_adventure_compendium_documents` to replace existing documents, not duplicate them.
3. **Write the preparation plan** (next section). Change nothing before the DM approves it.
4. **Create the documents.** Read [adventure documents](references/adventure-documents.md) for the Markdown format, then call `create_adventure_compendium_document`. Documents cost no credits.
5. **Preview the package.** One package builds the scenes and fills them: creatures, encounters, GM notes, traps, loot and portals name a new scene by its `sceneBuildKey`. Read [adventure packages](references/adventure-packages.md) for the structure and a worked example, load the `adventurePackage` contract with `get_authoring_payload_schema`, and call `preview_adventure_package`. Preview changes nothing in play.
6. **Show the preview and get the credit ceiling approved.** Show each scene's diff and warnings, every generation prompt, and `estimate` (1 credit is 1,000,000 micros). Propose `estimate.reservationCreditMicros` as the ceiling. A package with no generated asset estimates 0; when the DM asked for nothing paid, confirm that before going on.
7. **Apply and poll.** Call `apply_adventure_package` with `campaignId`, `packageId`, the approved `previewHash` and the ceiling as `maxEstimatedCreditMicros`. `pending` means apply stopped at an item that is still running, and nothing after it has run yet. Poll that item's child operation, then call apply again with the same arguments to resume. Stop at `completed`. [Preview and apply](references/preview-and-apply.md) says what to poll for each item.
8. **Add what the package cannot carry.** Locks and other object interactions, terrain interactions, a trap attached to a host entity in a new scene, and note anchors or loot access that name a prop the blueprint creates. Read those props' ids with `get_scene`, then add them with the sibling skills.
9. **Review briefings** [against affected scenes](references/briefing-review.md). Only [attach a supplied video](references/briefings.md) when requested.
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

Make low-risk creative choices yourself. Ask when a choice changes cost, the campaign used, or what players can see. When the DM rules out paid work and no owned map or kit fits a scene, offer the choices (upload a map, bare ground, generation) instead of generating.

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

The result's `id` equals `operationId`. Keep it and `updatedAt` to replace it later.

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
- Check rosters, positions and audiences in `list_encounter_presets` and `list_scene_encounter_drafts`. Leave new initiative rows unresolved. Missing scores can wait for play. Preserve existing rolls and requests.
- Verify any assigned [briefing](references/briefing-review.md) with `get_campaign_briefings` and private playback.

**Report.** Name the campaign, scenes with IDs, document audiences, creatures placed, note/trap/loot/encounter counts, credits against ceiling, unstarted drafts and omissions with reasons. For encounter setup use `script-outset-encounters`.
