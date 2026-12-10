# Zilemoji

Zilemoji is a small, responsive emoji gallery with search, category filters, local favorites, copy-to-clipboard, and 2,264 sequence-matched SVG illustrations. The catalog contains exactly 2,264 Unicode 16 emoji entries; the art depicts each emoji rather than using category placeholders.

## Run locally

The site is static and has no build step. From the repository root, run:

```sh
python3 -m http.server 8000
```

Then open `http://localhost:8000`.

## Emoji data

`data/emojis.json` is generated from the fully-qualified entries in Unicode Emoji 16.0's `emoji-test.txt`. The collection includes all entries from eight categories and a selected 744-entry slice of People & Body to keep the catalog at 2,264 entries while representing every category.

The SVGs are imported from Twemoji v17.0, with selectors normalized only when the source uses an equivalent filename. The 14 entries without Twemoji source art (keycaps, copyright, and registered) have dedicated SVG drawings. To regenerate the vectors, check out the pinned source revision and pass its SVG folder:

```sh
git clone https://github.com/jdecked/twemoji.git /tmp/twemoji
git -C /tmp/twemoji checkout b6b55fef1e8636b540a6d016a4729ca8cdf2e60b
python3 scripts/generate-vectors.py /tmp/twemoji/assets/svg
```

The Unicode data file is copyright © 2024 Unicode, Inc. and is included with its source header and terms-of-use reference. See [ATTRIBUTION.md](ATTRIBUTION.md) for emoji artwork credits and licensing.
