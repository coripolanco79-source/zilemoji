#!/usr/bin/env python3
"""Build Zilemoji's 2,264-entry catalog from Unicode Emoji 16.0 test data."""

import json
import re
import sys
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "emoji-test.txt"
OUTPUT = ROOT / "data" / "emojis.json"
TARGET_COUNT = 2264
PEOPLE_CATEGORY = "People & Body"
SKIN_TONES = set(range(0x1F3FB, 0x1F400))


def parse_source():
    groups = OrderedDict()
    current_group = None
    current_subgroup = ""
    for line in SOURCE.read_text(encoding="utf-8").splitlines():
        if line.startswith("# group: "):
            current_group = line.split(": ", 1)[1]
            groups[current_group] = []
            continue
        if line.startswith("# subgroup: "):
            current_subgroup = line.split(": ", 1)[1]
            continue
        if "; fully-qualified" not in line:
            continue

        codepoint_text, detail = line.split(";", 1)
        codepoints = [int(value, 16) for value in codepoint_text.split()]
        match = re.search(r"#\s+.+?\s+E\d+(?:\.\d+)?\s+(.+)$", detail)
        if not match:
            raise ValueError(f"Unable to parse emoji name: {line}")
        groups[current_group].append(
            {
                "codepoints": [f"{value:04x}" for value in codepoints],
                "emoji": "".join(chr(value) for value in codepoints),
                "name": match.group(1),
                "category": current_group,
                "subgroup": current_subgroup,
            }
        )
    return groups


def choose_people(entries, target_count):
    base = [entry for entry in entries if not any(int(cp, 16) in SKIN_TONES for cp in entry["codepoints"])]
    base_keys = {tuple(entry["codepoints"]) for entry in base}
    variants = OrderedDict()
    for entry in entries:
        points = tuple(cp for cp in entry["codepoints"] if int(cp, 16) not in SKIN_TONES)
        if points not in base_keys:
            continue
        if not any(int(cp, 16) in SKIN_TONES for cp in entry["codepoints"]):
            continue
        variants.setdefault(points, []).append(entry)

    selected = list(base)
    remaining = target_count - len(base)
    if remaining < 0:
        raise ValueError(f"Target of {target_count} is smaller than the {len(base)} base emoji")
    variant_groups = list(variants.items())
    for pass_index in range(max((len(choices) for _, choices in variant_groups), default=0)):
        for group_index, (_, choices) in enumerate(variant_groups):
            if pass_index < len(choices) and len(selected) < target_count:
                selected.append(choices[(group_index + pass_index) % len(choices)])
    if len(selected) != target_count:
        raise ValueError(f"Expected {target_count} selected people emoji, found {len(selected)}")
    return selected


def build():
    groups = parse_source()
    other_entries = [entry for group, entries in groups.items() if group != PEOPLE_CATEGORY for entry in entries]
    people_count = TARGET_COUNT - len(other_entries)
    people_entries = choose_people(groups[PEOPLE_CATEGORY], people_count)
    selected = other_entries + people_entries
    original_order = {
        tuple(entry["codepoints"]): index
        for index, entry in enumerate(entry for group in groups.values() for entry in group)
    }
    selected.sort(key=lambda entry: original_order[tuple(entry["codepoints"])])

    output = []
    for entry in selected:
        key = "-".join(entry["codepoints"])
        entry["id"] = key
        output.append(entry)
    if len(output) != TARGET_COUNT:
        raise ValueError(f"Expected {TARGET_COUNT} emoji, found {len(output)}")
    OUTPUT.write_text(json.dumps(output, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Wrote {len(output):,} emoji to {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    try:
        build()
    except Exception as error:
        print(error, file=sys.stderr)
        sys.exit(1)
