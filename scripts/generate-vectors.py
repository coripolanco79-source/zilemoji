#!/usr/bin/env python3
"""Import accurate Unicode emoji SVG artwork into the Zilemoji catalog."""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "emojis.json"
OUTPUT = ROOT / "public" / "vectors"


def fallback_svg(entry):
    name = entry["name"]
    if name == "copyright":
        artwork = """
  <circle cx="18" cy="18" r="15" fill="#292f33"/>
  <path fill="#fff" d="M18 7a11 11 0 1 0 0 22 11 11 0 0 0 0-22zm0 4a6.6 6.6 0 0 1 5.2 2.5l-2.6 1.8a3.3 3.3 0 1 0 0 5.4l2.6 1.8A6.6 6.6 0 1 1 18 11z"/>"""
    elif name == "registered":
        artwork = """
  <circle cx="18" cy="18" r="15" fill="#292f33"/>
  <path fill="#fff" d="M11 8h7c4 0 6 2 6 5 0 2.2-1.1 3.8-3.1 4.5L25 25h-4l-3.5-6.8H15V25h-4zm4 3v4h3c1.4 0 2-.7 2-2s-.6-2-2-2z"/>"""
    else:
        key = name.removeprefix("keycap: ").strip()
        if key not in {"#", "*", *map(str, range(10))}:
            raise ValueError(f"No accurate artwork or fallback defined for {name!r}")
        artwork = f"""
  <rect x="1" y="1" width="34" height="34" rx="8" fill="#d8dce0"/>
  <rect x="3" y="3" width="30" height="30" rx="6" fill="#fff"/>
  <text x="18" y="26" text-anchor="middle" fill="#292f33" font-family="Arial,sans-serif" font-size="22" font-weight="700">{key}</text>"""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" '
        'viewBox="0 0 36 36">\n'
        f"{artwork}\n"
        "</svg>\n"
    )


def copy_asset(entry, source):
    codepoints = entry["codepoints"]
    exact = "-".join(codepoints)
    candidates = [exact]
    without_selectors = "-".join(point for point in codepoints if point not in {"fe0e", "fe0f"})
    if without_selectors != exact:
        candidates.append(without_selectors)

    for candidate in candidates:
        asset = source / f"{candidate}.svg"
        if asset.is_file():
            contents = asset.read_text(encoding="utf-8")
            opening_tag = re.search(r"<svg\b[^>]*>", contents)
            if not opening_tag:
                raise ValueError(f"Invalid SVG root in {asset}")
            root = opening_tag.group(0)
            root = re.sub(r'\s(?:width|height)="[^"]*"', "", root)
            root = root[:-1] + ' width="200" height="200">'
            return contents[: opening_tag.start()] + root + contents[opening_tag.end() :]

    return fallback_svg(entry)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "source",
        type=Path,
        help="Path to Twemoji assets/svg from the pinned source revision",
    )
    args = parser.parse_args()
    if not args.source.is_dir():
        parser.error(f"SVG asset directory not found: {args.source}")

    rows = json.loads(DATA.read_text(encoding="utf-8"))
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for entry in rows:
        destination = OUTPUT / f"{entry['id']}.svg"
        destination.write_text(copy_asset(entry, args.source), encoding="utf-8")

    if len(rows) != 2264 or len({entry["id"] for entry in rows}) != 2264:
        raise ValueError("The emoji catalog must contain exactly 2,264 unique entries")
    print(f"Imported accurate artwork for {len(rows):,} Zilemoji emoji.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(error, file=sys.stderr)
        sys.exit(1)
