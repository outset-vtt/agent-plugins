# Release Outset Creator

Requires Python 3 and Git.

## What users track

Claude Code and Codex install the plugin from this repository's `main` branch through the marketplace manifests (`.claude-plugin/marketplace.json` and `.agents/plugins/marketplace.json`). A user receives a change when the plugin `version` changes, so every change to a skill or manifest that should reach users needs a version bump in both `plugins/outset-creator/.claude-plugin/plugin.json` and `plugins/outset-creator/.codex-plugin/plugin.json`. `validate.py` fails when the two differ.

## Before you merge

```sh
python3 scripts/validate.py
python3 scripts/test_packaging.py
claude plugin validate .
claude plugin validate plugins/outset-creator
```

`validate.py` checks:

- both marketplace manifests, both plugin manifests and the bundled `.mcp.json`;
- each skill's metadata, size limits and links;
- that every tool a skill names is in `scripts/outset-tool-names.txt`, the list of tools the Outset server advertises;
- that every skill a skill names exists, and that the README lists every skill;
- that authoring-guide links are pinned to the release in `scripts/guide-version.txt`.

A backticked field or status that starts with a verb such as `set_` or `end_` looks like a tool name to the check. Add it to `scripts/not-tool-names.txt` after confirming it is not meant to be a tool.

## Changes to shared lessons

Files listed in `scripts/shared-skill-digests.json` are bundled copies of lessons used by multiple Outset assistants. Propose an improvement with a user example or diff in this repository. A maintainer reconciles it in the shared source and refreshes the copy and digest together. Public validation and standalone downloads work offline. Host-specific routing and setup are maintained here.

For changes to concept creation, map iteration or paid model handoff, use the [continuous artwork conversation check](artwork-review.md).

## Refresh the tool list

Outset maintainers regenerate `scripts/outset-tool-names.txt` from the application repository whenever tools are added, renamed or removed:

```sh
cd apps/realtime
node --import tsx src/mcpToolListingDump.ts | node -e 'const t=JSON.parse(require("fs").readFileSync(0,"utf8"));console.log(t.map(x=>x.name).sort().join("\n"))' > /path/to/agent-plugins/scripts/outset-tool-names.txt
```

Then run `validate.py`. A failure names the skill file that mentions a tool the server no longer has; update that skill in the same change.

## Smoke-test the install

Install from your checkout into throwaway configurations, so your own setup is untouched:

```sh
CLAUDE_CONFIG_DIR=$(mktemp -d) sh -c 'claude plugin marketplace add "$PWD" && claude plugin install outset-creator@outset-vtt && claude mcp list'
CODEX_HOME=$(mktemp -d) sh -c 'codex plugin marketplace add "$PWD" && codex plugin add outset-creator@outset-vtt && codex mcp list'
```

Both must report the plugin installed and the `outset` server present and waiting for sign-in.

## Publish the release

Update `RELEASE_NOTES.md`, commit to `main`, then dispatch **Publish verified release**. The workflow reruns validation and packaging, checks that the pinned guide release exists, creates a draft release with `outset-creator.zip`, one ZIP per skill and `SHA256SUMS`, compares every uploaded asset with the local build, and publishes. It refuses an existing version tag.

The packager includes tracked plugin files and the license only, and normalizes timestamps and permissions so repeated builds produce identical bytes. Stage new skill files before packaging locally. Keep `dist/` out of commits.
