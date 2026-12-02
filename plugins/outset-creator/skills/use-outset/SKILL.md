---
name: use-outset
description: Start here for any Outset request. Checks the Outset connection, signs in, lists campaigns and scenes, picks the right Outset skill, and gives the rules every Outset tool follows. Use for "connect Outset", "list my campaigns", "Outset tools are missing", or when unsure which skill fits. Not for the work itself once another Outset skill covers it.
---

# Use Outset

Outset is a 3D virtual tabletop for D&D 5e (SRD 5.2.1). Your agent works in the user's Outset account through the Outset MCP server. This skill gets the connection working, finds the campaign, and routes to the skill that owns the task.

## Check the connection

Look for a tool named `list_campaign_scenes`. Hosts prefix tool names (for example `mcp__plugin_outset-creator_outset__list_campaign_scenes`), so match on the final name.

**The tool exists.** Call it. It takes no arguments and returns every campaign the account can open, the caller's role in each, and the scenes in menu order. An empty list is a valid answer for a new account.

**The tool exists but returns an authentication error.** The user needs to sign in. No API key is involved; sign-in happens in the browser with their Outset account.

| Host | Sign in |
| --- | --- |
| Claude Code | Run `/mcp`, choose the Outset server and sign in |
| Codex | Run `codex mcp login outset` in a terminal, then start a new session |
| Claude (web or desktop) | Open the Outset Creator plugin's **Connectors** tab and connect Outset |

**No Outset tools exist.** The connection is not installed in this host. The Outset Creator plugin includes it. Give the user the commands for their host, then ask them to sign in as above and start a new session.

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
2. Match the campaign and scene the user named. If more than one campaign could match, ask which one. Never create a campaign or scene to replace one you cannot find.
3. Check the role. Preparing and changing a campaign needs the DM role there.
4. Carry the exact `campaignId` and `sceneId` from the result into later calls.

## Pick the skill

| The user wants to | Skill |
| --- | --- |
| Turn an adventure (PDF, notes, an idea) into a prepared campaign | `prepare-outset-adventures` |
| Build or change one scene: map, grid, terrain, props, lighting | `build-outset-scenes` |
| Create or edit monsters and their tokens | `manage-outset-monsters` |
| Create or edit player characters and named NPCs | `manage-outset-characters` |
| Add traps, loot, doors, portals, interactive objects, private GM notes | `add-outset-traps-loot-and-doors` |
| Set up or run encounters, roll tables, macros, sound cues | `script-outset-encounters` |
| Track quests, clocks and campaign flags | `track-outset-campaign-state` |
| Generate or upload models, images, Handouts, audio | `generate-outset-assets` |
| Author a modular terrain kit | `create-outset-terrain-kits` |
| Find, buy, install or publish Marketplace products; install rules | `use-outset-marketplace` |
| Write custom monsters, items, species, spells or a readable rulebook | `author-outset-compendium` |

If a task spans several rows, start with `prepare-outset-adventures` for whole adventures, otherwise do the rows in the order above.

## Rules every Outset tool follows

The server has about 290 tools. Search them by the words in the table above. These rules hold across all of them:

1. **Read before you write.** Get ids from list and get tools. Pass back the revision you last read. A revision conflict returns the current state; reload and redo the change on top of it.
2. **Load strict shapes on demand.** Scene, adventure, monster, item, interaction and tracker payloads have full schemas behind `get_authoring_payload_schema`. Load the contract before building one of those payloads.
3. **Preview, then apply.** Scene builds, adventure packages, trap, loot and note batches, portal links and interactions have a preview step. Show the user the preview and apply only that exact preview.
4. **Paid work needs approval first.** Generation and Marketplace purchases spend the user's credits. Show the estimate, propose a credit ceiling, and wait for a yes. Changing the request means a new estimate.
5. **Destructive work needs an explicit request.** Delete, remove, unlink, replace and revert only when the user asked for that exact target.
6. **Use a fresh UUID for each new write.** Repeating the same id with the same input is a safe retry after a timeout. A changed input needs a new id.
7. **Poll long work to the end.** Builds, batches and operations return an id. Poll the matching get tool until a terminal status. `queued` and `running` are not success.
8. **Private stays private.** GM notes, traps, hidden creatures and concealed loot are visible only to the DM until a reveal or visibility tool names an audience. Reveal only when the user says who should see what.
9. **Live-table tools affect players immediately.** Starting an encounter, advancing a turn, playing a sound cue or operating a door changes what players see or hear. Call them when the user is running the game or asks for it.

## Finish

For a connection request, report the signed-in result: the campaigns found, the user's role in each, and the scene count. Then say which skill fits the task they described. If sign-in or installation is still needed, give the exact step for their host and stop there.
