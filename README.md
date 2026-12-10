# Zilemoji

Zilemoji is a small, responsive emoji gallery with search, category filters, local favorites, copy-to-clipboard, and 2,264 original SVG illustrations. It contains exactly 2,264 emoji entries, with original fan-favorite artwork for ten of them.

## Run locally

The site is static and has no build step. From the repository root, run:

```sh
python3 -m http.server 8000
```

Then open `http://localhost:8000`.

## Emoji data

`data/emojis.json` is generated from the fully-qualified entries in Unicode Emoji 16.0's `emoji-test.txt`. The collection includes all entries from eight categories and a selected 744-entry slice of People & Body to keep the catalog at 2,264 entries while representing every category. Regenerate it with:

```sh
python3 scripts/generate-emoji-data.py
python3 scripts/generate-vectors.py
```

The Unicode data file is copyright © 2024 Unicode, Inc. and is included with its source header and terms-of-use reference. The SVG illustrations in `public/vectors/` are original Zilemoji artwork; the grinning-face SVG is based on the artwork supplied for this project.
