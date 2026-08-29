#!/usr/bin/env python3
"""Resolve every relative markdown link in the repository.

Checks link TARGETS exist on disk, and that any '#anchor' matches a heading in
the target file. External (http/https) links are not fetched — a link checker
that hits the network fails for reasons unrelated to this repository.
"""
import re, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
HEADING = re.compile(r"^#{1,6}\s+(.*)$", re.MULTILINE)


def slug(text: str) -> str:
    text = re.sub(r"[`*_]", "", text).strip().lower()
    text = "".join(c for c in text if unicodedata.category(c)[0] in "LNZ" or c in "- ")
    return re.sub(r"[\s]+", "-", text).strip("-")


def anchors(path: Path) -> set[str]:
    return {slug(h) for h in HEADING.findall(path.read_text(encoding="utf-8"))}


def main() -> int:
    failures = []
    for md in sorted(ROOT.rglob("*.md")):
        if ".github" in md.parts:
            continue
        for raw in LINK.findall(md.read_text(encoding="utf-8")):
            target = raw.split(" ", 1)[0].strip()
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            if target.startswith("#"):
                path, frag = md, target[1:]
            else:
                path_part, _, frag = target.partition("#")
                path = (md.parent / path_part).resolve()
                if not path.exists():
                    failures.append(f"{md.relative_to(ROOT)} -> {target} (missing)")
                    continue
                if path.is_dir():
                    continue
            if frag and path.suffix == ".md" and slug(frag) not in anchors(path):
                failures.append(f"{md.relative_to(ROOT)} -> {target} (no such heading)")

    for f in failures:
        print(f"BROKEN: {f}")
    print(f"{len(failures)} broken link(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
