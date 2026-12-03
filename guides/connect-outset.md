# Set up Outset with your agent

Installing the Outset Creator plugin gives your agent the Outset skills and the Outset connection together. Then you sign in once with your Outset account. No API key is involved.

To have your agent do the install, paste this into Claude Code or Codex: "Install the Outset Creator plugin from https://github.com/outset-vtt/agent-plugins, then tell me how to sign in."

## Claude Code

```sh
claude plugin marketplace add outset-vtt/agent-plugins
claude plugin install outset-creator@outset-vtt
```

Start Claude Code, run `/mcp`, choose the Outset server and sign in. Your browser opens the Outset consent page; choose **Allow connection**.

## Codex

```sh
codex plugin marketplace add outset-vtt/agent-plugins
codex plugin add outset-creator@outset-vtt
codex mcp login outset
```

Your browser opens the Outset consent page; choose **Allow connection**. Start a new Codex session afterwards so it loads the skills and tools. Inside Codex, `/plugins` shows the plugin and lets you turn it on or off.

## Claude on the web or desktop

1. Open **Plugins** in the sidebar, choose **Add**, then **Add marketplace**, then **Add from a repository**. Enter `outset-vtt/agent-plugins`, select it, and choose **Sync**.
2. Open **Outset creator** in the list and choose **Add**.
3. Next to the **outset** connector, choose **Connect**, then **Continue**, then **Add**. Keep the detected sign-in settings.
4. Sign in to Outset if asked and choose **Allow connection**. The connector shows **Connected**.

If your organization manages plugins or connectors, an owner may need to allow them first.

## Check that it works

Ask your agent:

> List my Outset campaigns and scenes.

You should see each campaign, your role in it, and its scenes. A new account with no campaigns returns an empty list, which still means the connection works.

## Connect without the plugin

Any agent that supports remote MCP servers with browser sign-in can connect directly. You get the tools without the skills.

**Server URL:** `https://api.outset-vtt.gg/mcp`

| Host | Command or steps |
| --- | --- |
| Claude Code | `claude mcp add --transport http --scope user outset https://api.outset-vtt.gg/mcp`, then `/mcp` and sign in |
| Codex | `codex mcp add outset --url https://api.outset-vtt.gg/mcp` (sign-in starts by itself; if it does not, run `codex mcp login outset`) |
| Claude | **Plugins > Add > Add custom connector**, enter the URL, keep the detected sign-in settings |
| Other | Add a remote HTTP MCP server with the URL and choose OAuth. Outset registers your client automatically; leave client id and secret empty |

If you connected this way before and now install the plugin, keep either one. Both point at the same server and your agent connects once.

## Troubleshooting

| What you see | What to do |
| --- | --- |
| The agent says it has no Outset tools | Start a new session after installing. In Claude Code check `/mcp`; in Codex check `codex mcp list` |
| "Needs authentication" or "Not logged in" | Sign in: `/mcp` in Claude Code, `codex mcp login outset` in Codex, **Connect** next to the outset connector on the plugin page in Claude |
| The browser shows the Outset sign-in page instead of the consent page | Sign in to Outset first; you are returned to the consent page |
| Your campaign is missing from the list | You are signed in to a different Outset account, or you are not a member of that campaign |
| Reading works but a change is refused | Changing a campaign needs the DM role in that campaign |
| A change is refused for a missing permission | Revoke the connection on [your connected agents page](https://api.outset-vtt.gg/oauth/connections), then sign in again from your agent |
| `outset-creator@agent-plugins` is not found | The marketplace is named `outset-vtt`: use `outset-creator@outset-vtt` |
| The connection fails outright | Use the API URL ending in `/mcp`, not the app URL. Check that your network allows `api.outset-vtt.gg` |

## Disconnect

Open [your connected agents page](https://api.outset-vtt.gg/oauth/connections) and choose **Revoke access**. That ends the agent's access immediately. To remove the plugin: `claude plugin uninstall outset-creator@outset-vtt` or `codex plugin remove outset-creator@outset-vtt`.
