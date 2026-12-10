#!/usr/bin/env python3
"""Validate the marketplace and plugin manifests, every skill, and local links."""
import hashlib
import json
import re
from pathlib import Path
from check_links import check_links

root = Path(__file__).resolve().parents[1]
# The compendium-authoring-guide release that skill links are pinned to.
GUIDE_VERSION = (root / "scripts/guide-version.txt").read_text().strip()
# Tool names the Outset server advertises; see guides/releasing.md to refresh.
TOOLS = set((root / "scripts/outset-tool-names.txt").read_text().split())
TOOL_VERB = re.compile(
    r"^(get|list|create|update|delete|preview|estimate|view|set|save|apply|approve|retry|search|install"
    r"|purchase|publish|begin|complete|finalize|resolve|inspect|add|remove|start|advance|end|cancel|submit"
    r"|generate|revert|refresh|review|rename|reveal|revoke|conceal|roll|validate|draft|plan|place|link"
    r"|unlink|relocate|restore|archive|unarchive|stage|derive|prepare|enhance|discard|upsert|transition"
    r"|trigger|reset|change|operate|transfer|discover|activate|play|project|replace|reject|regenerate"
    r"|resume)_")
# Backticked identifiers that start like a tool but are fields or statuses.
NOT_TOOLS = set((root / "scripts/not-tool-names.txt").read_text().split())
MCP = {"mcpServers": {"outset": {"type": "http", "url": "https://api.outset-vtt.gg/mcp"}}}

claude_market = json.loads((root / ".claude-plugin/marketplace.json").read_text())
codex_market = json.loads((root / ".agents/plugins/marketplace.json").read_text())
assert claude_market["name"] == codex_market["name"] == "outset-vtt"
plugins = sorted(path for path in (root / "plugins").iterdir() if path.is_dir())
assert [entry["name"] for entry in claude_market["plugins"]] == [plugin.name for plugin in plugins]
assert [entry["name"] for entry in codex_market["plugins"]] == [plugin.name for plugin in plugins]
count = 0
for plugin in plugins:
    codex = json.loads((plugin / ".codex-plugin/plugin.json").read_text())
    claude = json.loads((plugin / ".claude-plugin/plugin.json").read_text())
    assert codex["name"] == claude["name"] == plugin.name
    assert re.fullmatch(r"\d+\.\d+\.\d+", codex["version"])
    assert codex["version"] == claude["version"], "Both manifests carry the same version"
    assert codex["description"] == claude["description"] and codex["author"]["name"]
    assert codex["skills"] == "./skills/" and codex["mcpServers"] == "./.mcp.json"
    assert json.loads((plugin / ".mcp.json").read_text()) == MCP
    interface = codex["interface"]
    for field in ("displayName", "shortDescription", "longDescription", "developerName", "category",
                  "composerIcon", "logo", "privacyPolicyURL"):
        assert interface[field], field
    assert len(interface["displayName"]) <= 30 and len(interface["shortDescription"]) <= 30
    for icon in (interface["composerIcon"], interface["logo"]):
        assert (plugin / icon).is_file(), icon
    skills = sorted(path for path in (plugin / "skills").iterdir() if path.is_dir())
    assert skills, "No skills found"
    names = {skill.name for skill in skills}
    for skill in skills:
        text = (skill / "SKILL.md").read_text()
        match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        assert match, f"Missing frontmatter: {skill.name}"
        # Claude skill uploads reject any key but these two, so keep to them.
        header = dict(line.split(": ", 1) for line in match[1].splitlines())
        assert set(header) == {"name", "description"}, skill.name
        assert header["name"] == skill.name and len(skill.name) < 64
        assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", skill.name)
        assert 80 <= len(header["description"]) <= 400, f"{skill.name}: description length"
        assert "Not for " in header["description"], f"{skill.name}: say what the skill is not for"
        assert len(text.split()) <= 1300, f"{skill.name}: move detail from SKILL.md into references/"
        for page in skill.rglob("*.md"):
            body = page.read_text()
            where = page.relative_to(root)
            assert "[TODO" not in body and "\u2014" not in body, where
            assert len(body.split()) <= 1700, f"{where}: split this reference"
            for word in re.findall(r"`([a-z][a-z0-9]*(?:_[a-z0-9]+)+)`", body):
                if TOOL_VERB.match(word) and word not in NOT_TOOLS:
                    assert word in TOOLS, f"{where}: `{word}` is not an Outset tool"
            for other in re.findall(r"`((?:[a-z0-9]+-)+outset(?:-[a-z0-9]+)*|use-outset)`", body):
                assert other in names, f"{where}: `{other}` is not a skill in this plugin"
            for link in re.findall(r"https://github.com/outset-vtt/compendium-authoring-guide[^)\s]*", body):
                assert re.match(r"https://github.com/outset-vtt/compendium-authoring-guide/(?:blob|tree)/v"
                                + re.escape(GUIDE_VERSION) + r"(?:/|$)", link), f"Pin guide links to v{GUIDE_VERSION}: {link}"
        count += 1
    readme = (root / "README.md").read_text()
    for skill in names:
        assert f"skills/{skill}/SKILL.md" in readme, f"README does not list {skill}"
# Shared lessons are ordinary files in each download. Check them offline.
shared = json.loads((root / "scripts/shared-skill-digests.json").read_text())
skill_root = root / "plugins/outset-creator/skills"
for name, expected in shared.items():
    lesson = skill_root / name
    parts = Path(name).parts
    assert len(parts) == 3 and parts[0] in names and parts[1] in {"references", "scripts"}, name
    assert lesson.resolve() == lesson and lesson.is_file(), f"Missing regular shared file: {name}"
    assert hashlib.sha256(lesson.read_bytes()).hexdigest() == expected, f"Shared lesson changed: {name}"
check_links()
print(f"Validated {len(plugins)} plugin and {count} skills against {len(TOOLS)} Outset tools.")
