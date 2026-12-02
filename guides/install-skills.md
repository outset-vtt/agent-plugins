# Other ways to install

The [plugin install](connect-outset.md) is the supported route for Claude Code, Codex and Claude: it adds the skills and the connection together and updates in place. Use this page when you cannot install plugins, or want only some skills.

## Skills only, Claude Code

```sh
git clone --depth 1 https://github.com/outset-vtt/agent-plugins.git
mkdir -p ~/.claude/skills
cp -R agent-plugins/plugins/outset-creator/skills/* ~/.claude/skills/
```

For one project only, copy into that project's `.claude/skills/` instead. Then [connect without the plugin](connect-outset.md#connect-without-the-plugin).

## Skills only, Codex

```sh
git clone --depth 1 https://github.com/outset-vtt/agent-plugins.git
mkdir -p ~/.agents/skills
cp -R agent-plugins/plugins/outset-creator/skills/* ~/.agents/skills/
```

For one repository only, copy into its `.agents/skills/` instead. Then [connect without the plugin](connect-outset.md#connect-without-the-plugin).

## Skill ZIPs for Claude

Each [release](https://github.com/outset-vtt/agent-plugins/releases/latest) attaches one ZIP per skill. In Claude, open **Customize > Skills**, upload the ZIPs you want, and turn them on. Then add Outset as a custom connector as described in [connect without the plugin](connect-outset.md#connect-without-the-plugin).

`outset-creator.zip` in the same release is the whole plugin. Claude accepts it under **Customize > Plugins > Add > Upload plugin**.

## Verify a download

Download `SHA256SUMS` next to the ZIPs and run `shasum -a 256 -c SHA256SUMS` (macOS) or `sha256sum -c SHA256SUMS` (Linux).

## Update a copied install

Copied skills do not update themselves. Pull the repository and copy the directories again, or switch to the plugin install.
