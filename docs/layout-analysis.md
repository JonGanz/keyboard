# Layout analysis: `original.svg`

Render: `layout/original-render.png`. Data: `layout/keys_left.csv`, `layout/holes_left.csv`.

## SVG layers

| Layer | Visible | Content |
|---|---|---|
| Iris | no | reference outline (holes) |
| Kyria | no | reference photo |
| Final Image | no | photo of built board (wood palm rest) |
| Total Shape | yes | case outline incl. palm rest, 168.6 × 233.9 mm |
| DoWhileTrue | yes | plate outline (153.4 × 131.8 mm), 31 MX cutouts, 15 holes |

Left half only. Right half assumed mirror. Annotated: `docs/img/layout-annotated.png`.

## Keys (per half: 31, total 62)

- Plate cutouts 15.45 × 13.85 mm (MX notched cutouts), so current board is MX.
- Pitch 19.05 mm (`U`) both axes.
- Main block: 6 cols × 4 rows = 24.
- Inner col 7: 2 keys at rows 2–3, shifted 0.5U down vs col 6.
- Thumbs: 5 keys in an arc (0°, 0°, −15°, −30°, −30°).

Column stagger (bottom-row Y, Ergogen frame, y up, origin = col 1 bottom key):

| Col | X | Bottom Y | Stagger vs prev |
|---|---|---|---|
| 1 | 0 | 0 | – |
| 2 | 19.05 | 0 | 0 |
| 3 | 38.10 | 4.76 | +0.25U |
| 4 | 57.15 | 7.14 | +0.125U |
| 5 | 76.20 | 4.76 | −0.125U |
| 6 | 95.25 | 2.38 | −0.125U |
| 7 (2 keys) | 114.40 | 11.86 | rows 2–3 only |

Thumbs (centre X, Y, rotation):

| # | X | Y | Rot |
|---|---|---|---|
| T1 | 47.62 | −19.05 | 0 |
| T2 | 66.67 | −16.67 | 0 |
| T3 | 87.27 | −21.28 | −15 |
| T4 | 106.80 | −29.72 | −30 |
| T5 | 116.36 | −13.24 | −30 (T4 + 1U along its column) |

T1/T2 sit 1.25U below and 0.5U right of cols 3/4.

## Anomalies

- Col 7 X is 114.40, which is 0.11 mm off a 19.05 grid (expected 114.30). Likely drawing error.
- T4/T5 measure 30.1°. Likely 30°.
- 15 holes are 2.1 mm (M2). Several sit between keys and must move if switch footprints/hotswap sockets need the space.

## Reproduce

1. Render `tools/extract-svg-paths.html` with headless Chromium (`--dump-dom`, `--allow-file-access-from-files`) next to a copy of the SVG named `orig.svg`; save the `#o` JSON.
2. `python3 tools/svg_keys_to_csv.py raw.json layout`
