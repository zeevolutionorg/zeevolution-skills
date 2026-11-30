"""Tests for scripts/release_notes.py"""

import pytest
from helpers import load_script

rn = load_script("scripts/release_notes.py")

pytestmark = pytest.mark.unit

CHANGELOG = """# 📝 Changelog

## 📑 Contents

- [🔜 Unreleased](#-unreleased)

---

## 🔜 Unreleased

- **Added — skill:** something not released yet.

## 🏷️ 10.2.0 — 2027-01-01

- A later release.

## 🏷️ 0.2.0 — 2026-11-30

- **Added — skill:** `strong-programmer`.

### 🔌 Delivery

- Release notes from the changelog.

## 🏷️ 0.1.0 — 2026-11-23

First release.
"""


def test_returns_only_the_requested_section_with_its_subsections():
    notes = rn.section(CHANGELOG, "0.2.0")
    assert notes == "- **Added — skill:** `strong-programmer`.\n\n### 🔌 Delivery\n\n- Release notes from the changelog.\n"


def test_does_not_confuse_versions_that_share_digits():
    assert rn.section(CHANGELOG, "0.2.0") != rn.section(CHANGELOG, "10.2.0")
    assert rn.section(CHANGELOG, "2.0") is None


@pytest.mark.parametrize("version", ["0.3.0", "Unreleased"])
def test_missing_or_undated_section_is_none(version):
    assert rn.section(CHANGELOG, version) is None


def test_empty_section_is_none():
    assert rn.section("## 🏷️ 0.2.0 — 2026-11-30\n\n## 🏷️ 0.1.0 — 2026-11-23\n\nFirst.\n", "0.2.0") is None


def test_main_accepts_the_tag_and_prints_the_notes(tmp_path, monkeypatch, capsys):
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text(CHANGELOG, encoding="utf-8")
    monkeypatch.setattr(rn, "CHANGELOG", changelog)
    rn.main(["v0.1.0"])
    assert capsys.readouterr().out == "First release.\n"


def test_main_fails_without_a_section(tmp_path, monkeypatch):
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text(CHANGELOG, encoding="utf-8")
    monkeypatch.setattr(rn, "CHANGELOG", changelog)
    with pytest.raises(SystemExit) as exc:
        rn.main(["v0.3.0"])
    assert "no dated section" in str(exc.value)
