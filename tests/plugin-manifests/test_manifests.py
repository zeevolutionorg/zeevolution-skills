"""Contract tests for .claude-plugin/ and .cursor-plugin/ manifests."""

import json

import pytest
from helpers import ROOT, load_script

pytestmark = pytest.mark.contract

release_notes = load_script("scripts/release_notes.py")


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


@pytest.mark.parametrize("folder", [".claude-plugin", ".cursor-plugin"])
def test_plugin_fields(folder):
    p = load(f"{folder}/plugin.json")
    assert p["name"] == "zeevolution-skills"
    assert p["license"] == "MIT"
    assert p["repository"] == "https://github.com/zeevolutionorg/zeevolution-skills"
    assert p["author"]["name"] == "Zeevolution"


@pytest.mark.parametrize("folder", [".claude-plugin", ".cursor-plugin"])
def test_marketplace_lists_the_plugin_from_repo_root(folder):
    m = load(f"{folder}/marketplace.json")
    assert m["name"] == "zeevolution"
    assert [(p["name"], p["source"]) for p in m["plugins"]] == [("zeevolution-skills", "./")]


def test_claude_skill_paths_exist():
    for rel in load(".claude-plugin/plugin.json")["skills"]:
        assert (ROOT / rel / "SKILL.md").exists(), rel


def test_cursor_points_at_skills_tree():
    assert load(".cursor-plugin/plugin.json")["skills"] == "./skills/"


def test_changelog_has_release_notes_for_the_manifest_version():
    version = load(".claude-plugin/plugin.json")["version"]
    changelog = (ROOT / "docs" / "CHANGELOG.md").read_text(encoding="utf-8")
    assert release_notes.section(changelog, version), f"docs/CHANGELOG.md: no dated section for {version}"
