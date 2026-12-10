#!/usr/bin/env python3
"""Generate one original Zilemoji SVG for each entry in emojis.json."""

import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "emojis.json"
OUTPUT = ROOT / "public" / "vectors"

SKIN_COLORS = {
    "1f3fb": "#f7d6bd",
    "1f3fc": "#ddb18d",
    "1f3fd": "#bd8061",
    "1f3fe": "#8f5a3e",
    "1f3ff": "#5a3829",
}

FACE_COLORS = ["#ffd94b", "#ffcf58", "#ffc64d", "#ffe06a", "#f7bd3d"]
OUTLINE_COLORS = ["#d99a16", "#d09218", "#c78e1d", "#dda21c"]


def safe_id(entry):
    return entry["id"]


def hash_value(text):
    return int(hashlib.sha1(text.encode("utf-8")).hexdigest()[:8], 16)


def face_svg(entry):
    name = entry["name"].lower()
    skin = "#ffd94b"
    points = set(entry["codepoints"])
    for codepoint, color in SKIN_COLORS.items():
        if codepoint in points:
            skin = color
            break

    hue = hash_value(entry["id"]) % len(FACE_COLORS)
    fill = skin if skin != "#ffd94b" else FACE_COLORS[hue]
    outline = OUTLINE_COLORS[hue % len(OUTLINE_COLORS)]
    highlight = "#fff5a6" if fill.startswith("#ff") or fill.startswith("#f7") or fill.startswith("#dd") else "#f3d5bd"

    cry = any(word in name for word in ("cry", "tear", "sob", "sad", "disappointed"))
    angry = any(word in name for word in ("angry", "rage", "pout", "frown"))
    happy = any(word in name for word in ("laugh", "grin", "smile", "joy", "beam"))
    heart = "heart" in name
    sunglasses = "sunglasses" in name or "cool" in name
    wink = "wink" in name
    party = "party" in name or "celebrat" in name

    if heart:
        eyes = """
          <path d="M76 91 C71 83 57 77 56 67 C55 58 67 54 74 63 C82 54 96 58 95 68 C94 78 82 84 76 91Z" fill="#f35f78"/>
          <path d="M124 91 C119 83 105 77 104 67 C103 58 115 54 122 63 C130 54 144 58 143 68 C142 78 130 84 124 91Z" fill="#f35f78"/>"""
    elif sunglasses:
        eyes = """
          <path d="M44 78 Q67 67 90 78 L87 102 Q84 114 67 113 Q52 112 49 101Z" fill="#253b68" stroke="#171c2d" stroke-width="5"/>
          <path d="M110 78 Q133 67 156 78 L153 102 Q150 114 133 113 Q116 112 113 101Z" fill="#253b68" stroke="#171c2d" stroke-width="5"/>
          <path d="M90 82 Q100 75 110 82" fill="none" stroke="#171c2d" stroke-width="6" stroke-linecap="round"/>"""
    elif wink:
        eyes = """
          <ellipse cx="74" cy="78" rx="9" ry="12" fill="#2b1a00"/>
          <path d="M116 82 Q129 66 142 82" fill="none" stroke="#2b1a00" stroke-width="7" stroke-linecap="round"/>"""
    elif angry:
        eyes = """
          <path d="M61 70 Q74 82 87 75" fill="none" stroke="#2b1a00" stroke-width="7" stroke-linecap="round"/>
          <path d="M113 75 Q126 82 139 70" fill="none" stroke="#2b1a00" stroke-width="7" stroke-linecap="round"/>
          <ellipse cx="74" cy="83" rx="7" ry="9" fill="#2b1a00"/>
          <ellipse cx="126" cy="83" rx="7" ry="9" fill="#2b1a00"/>"""
    else:
        eyes = """
          <ellipse cx="74" cy="78" rx="9" ry="12" fill="#2b1a00"/>
          <ellipse cx="126" cy="78" rx="9" ry="12" fill="#2b1a00"/>
          <circle cx="77" cy="72" r="3" fill="#fff"/>
          <circle cx="129" cy="72" r="3" fill="#fff"/>"""

    if cry:
        mouth = """
          <path d="M64 106 C57 121 60 140 71 149 C81 138 83 120 76 106Z" fill="#69c8f5" stroke="#399bd7" stroke-width="3"/>
          <path d="M124 106 C117 121 120 140 131 149 C141 138 143 120 136 106Z" fill="#69c8f5" stroke="#399bd7" stroke-width="3"/>
          <path d="M79 153 Q100 132 121 153" fill="none" stroke="#2b1a00" stroke-width="7" stroke-linecap="round"/>"""
    elif angry:
        mouth = '<path d="M78 151 Q100 128 122 151" fill="none" stroke="#2b1a00" stroke-width="7" stroke-linecap="round"/>'
    elif happy or party:
        mouth = """
          <path d="M58 112 C80 118 120 118 142 112 C140 146 118 160 100 160 C82 160 60 146 58 112Z" fill="#8a2a00"/>
          <rect x="50" y="104" width="100" height="19" fill="#fff"/>
          <ellipse cx="100" cy="160" rx="25" ry="15" fill="#ff6f91"/>
          <path d="M58 112 C80 118 120 118 142 112 C140 146 118 160 100 160 C82 160 60 146 58 112Z" fill="none" stroke="#2b1a00" stroke-width="4" stroke-linejoin="round"/>"""
    else:
        mouth = '<path d="M78 137 Q100 153 122 137" fill="none" stroke="#2b1a00" stroke-width="7" stroke-linecap="round"/>'

    party_marks = ""
    if party:
        party_marks = """
          <path d="M31 57 L151 17 L137 73Z" fill="#6254e8" stroke="#342e83" stroke-width="4" stroke-linejoin="round"/>
          <circle cx="158" cy="72" r="5" fill="#f36a91"/>
          <circle cx="171" cy="96" r="4" fill="#6254e8"/>
          <path d="M149 130 L163 137 M45 130 L31 137" stroke="#f36a91" stroke-width="6" stroke-linecap="round"/>"""

    cheek = ""
    if "blush" in name or "flushed" in name:
        cheek = '<ellipse cx="47" cy="119" rx="11" ry="6" fill="#ff9a9d" opacity=".75"/><ellipse cx="153" cy="119" rx="11" ry="6" fill="#ff9a9d" opacity=".75"/>'

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="200" height="200">
  <defs><clipPath id="face"><circle cx="100" cy="100" r="82"/></clipPath></defs>
  <circle cx="100" cy="100" r="82" fill="{fill}"/>
  <g clip-path="url(#face)">
    <circle cx="125" cy="130" r="82" fill="{outline}" opacity=".72"/>
    <circle cx="100" cy="100" r="74" fill="{fill}" opacity=".92"/>
    <ellipse cx="72" cy="66" rx="26" ry="16" fill="{highlight}" transform="rotate(-35 72 66)" opacity=".9"/>
  </g>
  {party_marks}
  <circle cx="100" cy="100" r="82" fill="none" stroke="{outline}" stroke-width="7"/>
  {eyes}
  {cheek}
  {mouth}
</svg>
"""


def object_svg(entry):
    name = entry["name"].lower()
    category = entry["category"]
    seed = hash_value(entry["id"])
    palette = [
        ("#8fd7ff", "#3d79a9"),
        ("#ffc96b", "#ad7330"),
        ("#b9df9a", "#668c4d"),
        ("#f7a4b8", "#b54d69"),
        ("#b9afff", "#6254b3"),
        ("#ff9d73", "#bd5a3b"),
    ]
    fill, outline = palette[seed % len(palette)]
    secondary = "#fff2b3"

    if category == "Animals & Nature":
        drawing = f"""
          <path d="M38 90 L34 38 L76 63 Q100 53 124 63 L166 38 L162 92 Q174 111 165 136 Q151 172 100 173 Q49 172 35 136 Q26 111 38 90Z" fill="{fill}" stroke="{outline}" stroke-width="7" stroke-linejoin="round"/>
          <ellipse cx="72" cy="104" rx="7" ry="9" fill="#2b1a00"/><ellipse cx="128" cy="104" rx="7" ry="9" fill="#2b1a00"/>
          <path d="M92 121 Q100 114 108 121 L100 129Z" fill="#b84c66"/>
          <path d="M100 129 Q94 141 85 136 M100 129 Q106 141 115 136" fill="none" stroke="{outline}" stroke-width="4" stroke-linecap="round"/>
          <path d="M53 125 L25 120 M54 136 L27 143 M147 125 L175 120 M146 136 L173 143" stroke="{outline}" stroke-width="3" stroke-linecap="round"/>"""
    elif category == "Food & Drink":
        drawing = f"""
          <path d="M100 36 C137 36 162 66 159 101 C156 145 130 166 100 166 C70 166 44 145 41 101 C38 66 63 36 100 36Z" fill="{fill}" stroke="{outline}" stroke-width="7"/>
          <path d="M100 40 C82 27 62 29 53 41 C73 48 89 52 100 40Z" fill="#79a95b" stroke="#4d783e" stroke-width="5"/>
          <ellipse cx="74" cy="76" rx="17" ry="12" fill="{secondary}" opacity=".75" transform="rotate(-30 74 76)"/>
          <circle cx="119" cy="118" r="7" fill="{outline}" opacity=".38"/>"""
    elif category == "Travel & Places":
        drawing = f"""
          <circle cx="100" cy="100" r="76" fill="{fill}" stroke="{outline}" stroke-width="7"/>
          <ellipse cx="100" cy="100" rx="32" ry="76" fill="none" stroke="{outline}" stroke-width="5"/>
          <path d="M24 100 H176 M34 72 Q100 92 166 72 M34 128 Q100 108 166 128" fill="none" stroke="{outline}" stroke-width="5"/>
          <circle cx="100" cy="100" r="8" fill="{secondary}" stroke="{outline}" stroke-width="4"/>"""
    elif category == "Activities":
        drawing = f"""
          <circle cx="100" cy="100" r="76" fill="{fill}" stroke="{outline}" stroke-width="7"/>
          <path d="M100 24 C125 50 125 150 100 176 M100 24 C75 50 75 150 100 176" fill="none" stroke="{outline}" stroke-width="6"/>
          <path d="M35 64 Q100 92 165 64 M35 136 Q100 108 165 136" fill="none" stroke="{outline}" stroke-width="6"/>
          <ellipse cx="69" cy="64" rx="20" ry="10" fill="{secondary}" opacity=".65" transform="rotate(-30 69 64)"/>"""
    elif category == "Objects":
        drawing = f"""
          <rect x="43" y="43" width="114" height="114" rx="28" fill="{fill}" stroke="{outline}" stroke-width="7" transform="rotate(8 100 100)"/>
          <rect x="67" y="67" width="66" height="66" rx="18" fill="{secondary}" stroke="{outline}" stroke-width="5" transform="rotate(-8 100 100)"/>
          <circle cx="100" cy="100" r="13" fill="{outline}"/>
          <path d="M100 64 V45 M100 136 V155 M64 100 H45 M136 100 H155" stroke="{outline}" stroke-width="6" stroke-linecap="round"/>"""
    elif category == "Symbols":
        if "heart" in name:
            drawing = f"""
              <path d="M100 169 C84 154 33 119 29 77 C25 37 74 25 100 60 C126 25 175 37 171 77 C167 119 116 154 100 169Z" fill="{fill}" stroke="{outline}" stroke-width="7" stroke-linejoin="round"/>
              <path d="M56 75 C57 58 72 52 84 61" fill="none" stroke="{secondary}" stroke-width="9" stroke-linecap="round"/>"""
        elif "star" in name:
            drawing = f"""
              <path d="M100 26 L121 73 L172 79 L134 115 L144 166 L100 143 L56 166 L66 115 L28 79 L79 73Z" fill="{fill}" stroke="{outline}" stroke-width="7" stroke-linejoin="round"/>
              <ellipse cx="77" cy="78" rx="16" ry="9" fill="{secondary}" opacity=".7" transform="rotate(-35 77 78)"/>"""
        else:
            drawing = f"""
              <path d="M100 28 L172 100 L100 172 L28 100Z" fill="{fill}" stroke="{outline}" stroke-width="7" stroke-linejoin="round"/>
              <ellipse cx="74" cy="72" rx="18" ry="11" fill="{secondary}" opacity=".72" transform="rotate(-40 74 72)"/>
              <circle cx="128" cy="127" r="10" fill="{outline}" opacity=".35"/>"""
    elif category == "Flags":
        drawing = f"""
          <circle cx="100" cy="100" r="82" fill="#fff" stroke="{outline}" stroke-width="7"/>
          <clipPath id="flag"><circle cx="100" cy="100" r="82"/></clipPath>
          <g clip-path="url(#flag)">
            <rect x="18" y="18" width="164" height="55" fill="{fill}"/>
            <rect x="18" y="73" width="164" height="55" fill="{outline}" opacity=".82"/>
            <rect x="18" y="128" width="164" height="55" fill="{secondary}"/>
            <circle cx="100" cy="100" r="14" fill="#fff" stroke="{outline}" stroke-width="4"/>
          </g>"""
    else:
        drawing = f"""
          <circle cx="100" cy="100" r="76" fill="{fill}" stroke="{outline}" stroke-width="7"/>
          <path d="M63 131 Q100 68 137 131" fill="none" stroke="{outline}" stroke-width="10" stroke-linecap="round"/>
          <circle cx="100" cy="84" r="18" fill="{secondary}" stroke="{outline}" stroke-width="5"/>"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="200" height="200">
  <defs><clipPath id="art"><circle cx="100" cy="100" r="82"/></clipPath></defs>
  {drawing}
</svg>
"""


def main():
    rows = json.loads(DATA.read_text(encoding="utf-8"))
    OUTPUT.mkdir(parents=True, exist_ok=True)

    special = {
        "1f600": "grinning-face.svg",
        "1f602": "laughing-face.svg",
        "1f622": "crying-face.svg",
        "1f60d": "heart-eyes.svg",
        "1f60e": "sunglasses-face.svg",
        "1f973": "party-face.svg",
        "2764-fe0f": "red-heart.svg",
        "1f431": "cat-face.svg",
        "1f525": "fire.svg",
        "1f44d": "thumbs-up.svg",
    }

    for entry in rows:
        emoji_id = safe_id(entry)
        target = OUTPUT / f"{emoji_id}.svg"
        if emoji_id in special:
            shutil.copyfile(OUTPUT / special[emoji_id], target)
            continue

        category = entry["category"]
        name = entry["name"].lower()
        face_names = (
            category == "Smileys & Emotion"
            or category == "People & Body"
            or any(word in name for word in ("face", "person", "woman", "man", "boy", "girl"))
        )
        svg = face_svg(entry) if face_names else object_svg(entry)
        target.write_text(svg, encoding="utf-8")

    print(f"Generated {len(rows):,} Zilemoji SVG vectors.")


if __name__ == "__main__":
    main()
