# Outset Creator

Skills and the Outset connection for your AI agent. Install once, sign in, and ask your agent to prepare adventures, build scenes, manage monsters and characters, and generate assets in [Outset](https://app.outset-vtt.gg/).

## Install

**Claude Code**

```sh
claude plugin marketplace add outset-vtt/agent-plugins
claude plugin install outset-creator@outset-vtt
```

Start Claude Code, run `/mcp`, choose the Outset server and sign in with your Outset account.

**Codex**

```sh
codex plugin marketplace add outset-vtt/agent-plugins
codex plugin add outset-creator@outset-vtt
codex mcp login outset
```

Sign in with your Outset account in the browser window that opens, then start a new Codex session.

**Claude on the web or desktop:** open **Plugins**, choose **Add > Add marketplace > Add from a repository**, enter `outset-vtt/agent-plugins`, add Outset creator, then choose **Connect** next to its outset connector.

**Or let your agent do it.** Paste this into Claude Code or Codex:

> Install the Outset Creator plugin from https://github.com/outset-vtt/agent-plugins, then tell me how to sign in.

The plugin includes the skills and the connection. You do not need an API key. [Setup guide and troubleshooting](guides/connect-outset.md) · [Other ways to install](guides/install-skills.md)

## Check that it works

Ask your agent:

> List my Outset campaigns and scenes.

You should see your campaigns, your role in each, and their scenes. Nothing is changed by this request.

## What you can ask for

| Ask your agent to… | Skill |
| --- | --- |
| "Help me start an adventure", "Prepare this adventure PDF in my campaign" | [prepare-outset-adventures](plugins/outset-creator/skills/prepare-outset-adventures/SKILL.md) |
| "Sketch two map layouts", "Build an encounter scene from this map" | [build-outset-scenes](plugins/outset-creator/skills/build-outset-scenes/SKILL.md) |
| "Add an ogre chieftain with a custom club attack" | [manage-outset-monsters](plugins/outset-creator/skills/manage-outset-monsters/SKILL.md) |
| "Create the innkeeper as an NPC with a shop inventory", "Build a level 3 fighter for Sam" | [manage-outset-characters](plugins/outset-creator/skills/manage-outset-characters/SKILL.md) |
| "Trap the corridor and put a locked chest in the vault" | [add-outset-traps-loot-and-doors](plugins/outset-creator/skills/add-outset-traps-loot-and-doors/SKILL.md) |
| "Set up the ambush, roll initiative, and start it when I say", "Add a wandering monster table" | [script-outset-encounters](plugins/outset-creator/skills/script-outset-encounters/SKILL.md) |
| "Track the cult's progress and the party's reputation" | [track-outset-campaign-state](plugins/outset-creator/skills/track-outset-campaign-state/SKILL.md) |
| "Draw three boss designs and revise the one I choose", "Make a model from my approved drawing" | [generate-outset-assets](plugins/outset-creator/skills/generate-outset-assets/SKILL.md) |
| "Make a crypt terrain kit" | [create-outset-terrain-kits](plugins/outset-creator/skills/create-outset-terrain-kits/SKILL.md) |
| "Find a tavern scene on the Marketplace and install it" | [use-outset-marketplace](plugins/outset-creator/skills/use-outset-marketplace/SKILL.md) |
| "Write my homebrew monsters and items so their rolls work" | [author-outset-compendium](plugins/outset-creator/skills/author-outset-compendium/SKILL.md) |
| "Take my turn", "Roll the save the DM asked for", "Start the fight and run the goblins" | [play-outset](plugins/outset-creator/skills/play-outset/SKILL.md) |

Your agent picks the skill from your request. [use-outset](plugins/outset-creator/skills/use-outset/SKILL.md) handles sign-in and routing.

## What to expect

- **You choose when to build.** Ask for a preview to leave the table unchanged. Ask to build a scene and your agent can apply free, non-destructive changes after checking the preview. Paid generation, destructive changes and adventure packages still require approval. Your client may ask for confirmation.
- **Nothing starts at the table until you say so.** Your agent prepares an encounter and shows you what is ready; it starts the encounter, which every player sees, only on your go-ahead.
- **Changing a campaign needs the DM role** in that campaign.
- **Private content stays private.** GM notes, traps and hidden creatures are visible only to you until you ask for a reveal.
- **You can disconnect at any time** on [your connected agents page](https://api.outset-vtt.gg/oauth/connections).

## Update

```sh
claude plugin marketplace update outset-vtt && claude plugin update outset-creator@outset-vtt
codex plugin marketplace upgrade outset-vtt
```

[Release notes](RELEASE_NOTES.md)

## Contribute

```sh
python3 scripts/validate.py
python3 scripts/test_packaging.py
```

`validate.py` checks the manifests, every skill's metadata and links, and that every tool a skill names exists on the Outset server. See [releasing](guides/releasing.md). Code, skills and original examples are [MIT licensed](LICENSE). Outset's [privacy policy](https://outset-vtt.gg/privacy-policy/) covers the hosted service.
