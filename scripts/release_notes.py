#!/usr/bin/env python3
"""Print one release's section of docs/CHANGELOG.md, used as the GitHub release notes.

The section is the one headed `## … <version> — <YYYY-MM-DD>`; "Unreleased" never matches,
so a release can't ship without a dated entry.

  python3 scripts/release_notes.py v0.2.0 > release-notes.md
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHANGELOG = ROOT / "docs" / "CHANGELOG.md"


def section(text, version):
    """The body of the version's dated section, without its heading; None when missing or empty."""
    heading = re.compile(rf"^## .*(?<![\d.]){re.escape(version)} — \d{{4}}-\d{{2}}-\d{{2}}$")
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines) if heading.match(line)), None)
    if start is None:
        return None
    body = []
    for line in lines[start + 1 :]:
        if line.startswith("## "):
            break
        body.append(line)
    notes = "\n".join(body).strip()
    return notes + "\n" if notes else None


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        sys.exit("usage: release_notes.py <version or v-tag>")
    version = args[0].removeprefix("v")
    notes = section(CHANGELOG.read_text(encoding="utf-8"), version)
    if notes is None:
        sys.exit(f"docs/CHANGELOG.md has no dated section with notes for {version}")
    print(notes, end="")


if __name__ == "__main__":
    main()
