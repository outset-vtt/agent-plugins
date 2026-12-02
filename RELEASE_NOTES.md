# Outset Creator 0.5.0

## One-step install

- The plugin now includes the Outset connection. Claude Code and Codex install the skills and the connection with two commands, then you sign in once. See the [README](https://github.com/outset-vtt/agent-plugins#install).
- This repository is a plugin marketplace for Claude Code, Claude and Codex. Updates arrive through `claude plugin update` and `codex plugin marketplace upgrade`.

## Skills

Twelve skills, up from four.

- New: `use-outset` (sign-in, campaign lookup, routing), `prepare-outset-adventures`, `manage-outset-characters`, `add-outset-traps-loot-and-doors`, `script-outset-encounters`, `track-outset-campaign-state`, `create-outset-terrain-kits`, `use-outset-marketplace`.
- `build-outset-scenes` is rewritten: composition and placement, blueprint patterns with worked examples, modular dungeons, and locking scenery on the map. It no longer tells agents to reject creature coordinates, which changed on the server in November.
- `generate-outset-assets` now covers Handouts, image enhancement, ambient loops, thumbnails, uploads and library housekeeping.
- `manage-outset-monsters` adds placing compendium monsters and a worked example.
- `author-outset-compendium` leads with Markdown templates.
- Every skill says what it is not for, names the skill that owns adjacent work, and ends with what to verify and report.

## Checks

- `validate.py` fails when a skill names a tool the Outset server does not have.
