---
name: use-outset
description: Start here for any Outset request. Checks the Outset connection, signs in, lists campaigns and scenes, picks the right Outset skill, and gives the rules every Outset tool follows. Use for "connect Outset", "list my campaigns", "Outset tools are missing", or when unsure which skill fits. Not for the work itself once another Outset skill covers it.
---

# Use Outset

Outset is a 3D virtual tabletop for D&D 5e (SRD 5.2.1). Your agent works in the user's Outset account through the Outset MCP server. This skill gets the connection working, finds the campaign, and routes to the skill that owns the task.

For a broad adventure idea or draft, use `prepare-outset-adventures`. For creature drawings, variants or revisions, use `generate-outset-assets`. For map sketches, layout variants or revisions, use `build-outset-scenes`. Check the connection when the next requested action uses the account.

## Before you start

- Tools: `list_campaign_scenes`.
- Scopes: `scenes:read`.
- The other Outset skills send you here when the Outset tools are missing. Start with the next section.

## Check the connection

Look for a tool named `list_campaign_scenes`. Hosts prefix tool names (for example `mcp__plugin_outset-creator_outset__list_campaign_scenes` in Claude Code), so match on the final name. If your host loads tools on demand, search its tool list for "Outset" before deciding the tools are missing.

**The tool exists.** Call it with no arguments. It returns one entry per campaign the account can open: `campaignId`, `campaignName`, `role` (`dm` or `player`), and `scenes` in menu order, each with `sceneId`, `label` and `status` (archived scenes are included). An empty list is valid for a new account and still proves the connection works.

**The call fails with an authentication error, or the host shows the Outset server as needing authentication.** The user needs to sign in. A host can hide a server's tools until sign-in, so check the host's server list (`/mcp` in Claude Code, `codex mcp list` for Codex) before concluding the connection is not installed. No API key is involved; sign-in happens in the browser with their Outset account. After sign-in, call `list_campaign_scenes` again.

| Host | Sign in |
| --- | --- |
| Claude Code | Run `/mcp`, choose the Outset server and sign in |
| Codex | Run `codex mcp login outset` in a terminal, then start a new session |
| Claude (web or desktop) | Open **Plugins**, open Outset creator, and choose **Connect** next to the outset connector |

**No Outset tools and no Outset server.** The connection is not installed in this host. The Outset Creator plugin includes it. Give the user the commands for their host, then ask them to sign in as above and start a new session.

```sh
# Claude Code
claude plugin marketplace add outset-vtt/agent-plugins
claude plugin install outset-creator@outset-vtt

# Codex
codex plugin marketplace add outset-vtt/agent-plugins
codex plugin add outset-creator@outset-vtt
```

To connect without the plugin, add `https://api.outset-vtt.gg/mcp` as a remote HTTP MCP server with OAuth sign-in. The [setup guide](https://github.com/outset-vtt/agent-plugins/blob/main/guides/connect-outset.md) covers every host and has a troubleshooting table.

Do not write Outset content to local files as a substitute for a missing connection unless the user asks for a draft.

## Pick the campaign

1. Call `list_campaign_scenes`.
2. Match the campaign and scene the user named. If more than one campaign could match, ask which one. Never create one to replace one you cannot find.
3. Check `role`. Building and preparing a campaign (scenes, adventures, monsters, traps, loot, GM notes) needs `dm`. If it is `player`, say so before attempting that work.
4. Carry the exact `campaignId` and `sceneId` from the result into later calls.

## Pick the skill

| The user wants to | Skill |
| --- | --- |
| Start or write an adventure, or prepare a module in a campaign | `prepare-outset-adventures` |
| Sketch or revise a map, or build one scene with grid, terrain, props and lighting | `build-outset-scenes` |
| Create or edit monsters and their tokens | `manage-outset-monsters` |
| Build player characters with a class and level; create or edit named NPCs | `manage-outset-characters` |
| Add traps, loot, doors, portals, interactive objects, private GM notes | `add-outset-traps-loot-and-doors` |
| Set up, start or run encounters, encounter scripts, roaming NPCs, roll tables, macros, sound cues | `script-outset-encounters` |
| Track quests, clocks and campaign flags | `track-outset-campaign-state` |
| Compare creature concept drawings, revise a chosen image, or generate or upload assets | `generate-outset-assets` |
| Author, install or publish your own modular terrain kit | `create-outset-terrain-kits` |
| Find, buy, install or publish Marketplace products; install rules releases and bought terrain kits | `use-outset-marketplace` |
| Write homebrew monsters, items, species, feats or spells as importable rules content, or a readable rulebook | `author-outset-compendium` |
| Play at a live table: take a turn, run a fight | `play-outset` |

If a task spans several rows, start with `prepare-outset-adventures` for a whole adventure. Otherwise work down the table: the scene first, then creatures, then what is keyed to them.

Two close calls: one custom monster for this campaign is `manage-outset-monsters`, while a homebrew monster to reuse or share is `author-outset-compendium`. Placing an asset in a scene is `build-outset-scenes`, while making the asset is `generate-outset-assets`.

## Rules every Outset tool follows

Find the server's tools by the words in the table above. These rules hold for all of them:

1. **Read before you write.** Get ids from list and get tools. Pass back the revision you last read. A revision conflict returns the current state; reload and redo the change on top of it.
2. **Load strict shapes on demand.** Scene, adventure, monster, character build, item, interaction and tracker payloads have full schemas behind `get_authoring_payload_schema`. Load the contract before building one of those payloads.
3. **Preview, then apply.** Apply only the exact preview. For scene builds, follow `build-outset-scenes`. Requested free, non-destructive scene changes need no second chat confirmation. Show the user the preview for adventure packages, trap, loot and note batches, portal links and interactions.
4. **Paid work needs approval first.** Generation and Marketplace purchases spend the user's credits. Amounts are in credit micros: 1 credit is 1,000,000 credit micros. Show the estimate, propose a credit ceiling, and wait for a yes. Changing the request means a new estimate.
5. **Destructive work needs an explicit request.** Delete, remove, unlink, replace and revert only when the user asked for that exact target.
6. **Use a fresh UUID v4 for each new write** that takes an operation, submission or package id. Repeating the same id with the same input is a safe retry after a timeout. A changed input needs a new id.
7. **Poll long work to the end.** Builds, batches and operations return an id. Poll the matching get tool until a terminal status. `queued` and `running` are not success.
8. **Private stays private.** GM notes, traps, hidden creatures and concealed loot are visible only to the DM until a reveal or visibility tool names an audience. Reveal only when the user says who should see what. The one exception: publishing a scene or adventure to the Marketplace packages its private DM content for the buyer's DM.
9. **Live-table tools affect players immediately.** Starting an encounter, advancing a turn, playing a sound cue or operating a door changes what players see or hear. Call them when the user is running the game or asks.

## Finish

**Verify.** The connection works only when `list_campaign_scenes` has returned a result in this session.

**Report.** For a connection request, report what `list_campaign_scenes` returned: each campaign's name, the user's role in it, and its scenes (or the scene count for a long list). Then say which skill fits the task they described. If sign-in or installation is still needed, give the exact step for their host and stop there.
