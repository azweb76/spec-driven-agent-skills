from __future__ import annotations

import json
from pathlib import Path

import check_gates as gates

ROOT = Path(__file__).resolve().parent.parent
EXPECTED_SKILLS = {
    "ai-native-bootstrap",
    "audit",
    "implementation",
    "intent-capture",
    "planning",
    "spec-authoring",
}


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def skill_dirs() -> list[Path]:
    return sorted(p.parent for p in (ROOT / "skills").glob("*/SKILL.md"))


def test_claude_marketplace_schema_and_root_plugin():
    market = _load(ROOT / ".claude-plugin" / "marketplace.json")
    assert market["name"] == "spec-driven-agent-skills"
    assert market["owner"]["name"] == "Dan Clayton"
    assert "azweb76" in market["owner"]["url"]
    assert market["metadata"]["description"]
    assert market["metadata"]["version"] == "0.1.0"
    assert len(market["plugins"]) == 1
    entry = market["plugins"][0]
    assert entry["name"] == "spec-driven-agent-skills"
    assert entry["source"] == "./"
    assert entry["license"] == "MIT"
    assert entry["homepage"].startswith("https://")
    assert "github.com/azweb76/spec-driven-agent-skills" in entry["repository"]
    assert entry["keywords"]


def test_claude_plugin_manifest_matches_marketplace_entry():
    plugin = _load(ROOT / ".claude-plugin" / "plugin.json")
    entry = _load(ROOT / ".claude-plugin" / "marketplace.json")["plugins"][0]
    assert plugin["name"] == entry["name"]
    assert plugin["version"] == entry["version"]
    assert plugin["license"] == "MIT"
    assert plugin["description"]
    assert "skills" not in plugin  # default skills/ scan, no duplicate copies


def test_codex_plugin_manifest_points_at_shared_skills():
    plugin = _load(ROOT / ".codex-plugin" / "plugin.json")
    assert plugin["name"] == "spec-driven-agent-skills"
    assert plugin["version"] == "0.1.0"
    assert plugin["license"] == "MIT"
    assert plugin["skills"] == "./skills/"
    skills_root = ROOT / plugin["skills"].lstrip("./")
    assert skills_root.is_dir()
    assert skills_root.resolve() == (ROOT / "skills").resolve()


def test_codex_marketplace_points_at_repo_root():
    market = _load(ROOT / ".agents" / "plugins" / "marketplace.json")
    assert market["name"] == "spec-driven-agent-skills"
    assert market["interface"]["displayName"]
    assert len(market["plugins"]) == 1
    entry = market["plugins"][0]
    assert entry["name"] == "spec-driven-agent-skills"
    assert entry["source"]["source"] == "local"
    assert entry["source"]["path"] == "./"
    assert entry["policy"]["installation"] == "AVAILABLE"
    assert entry["policy"]["authentication"] == "ON_INSTALL"
    assert entry["category"]


def test_every_skill_folder_is_discovered_with_claude_frontmatter():
    dirs = skill_dirs()
    names = {p.name for p in dirs}
    assert names == EXPECTED_SKILLS
    for folder in dirs:
        text = (folder / "SKILL.md").read_text(encoding="utf-8")
        fields, _, _ = gates.parse_frontmatter(text)
        assert fields.get("name") == folder.name
        description = fields.get("description")
        assert isinstance(description, str)
        assert len(description.strip()) >= gates.MIN_DESCRIPTION_LEN
