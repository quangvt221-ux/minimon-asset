# Minimon Pixel Craft — two production workflows

This is the Minimon-owned integration for [NB3 Pixel Character Craft](https://github.com/cayden970207/nb3-pixel-character-craft).
The upstream project supplies true-pixel art starters, mannequins, prompt recipes, native-pitch extraction and sheet assembly. Minimon adds two project-specific production paths.

## Workflow A — new Minimon characters

Create a new character from an approved concept in either HD Cartoon or True Pixel Art.

- 8 columns x 6 rows; each frame 300x300.
- Final master canvas: 2400x1800 PNG RGBA.
- True alpha from the first drawing pass; minimum 6px transparent safe margin per frame.
- Six Minimon animation rows in the approved order.
- Separate 128x128 RGBA avatar with gold rounded-square border.
- Preserve the 300x300 master. The Owner manually resizes frames to 256x256 for game import; this tool does not resize the master automatically.

## Workflow B — convert the existing HD library to Pixel Art

- Source: `Minimon/` (existing HD spritesheets).
- Destination: `Pixcelmon/` (existing parallel Pixel Art folder).
- Same basename as the HD source.
- 8 columns x 6 rows; each frame exactly 64x64.
- Final canvas: 512x384 PNG RGBA.
- Conversion must be an AI redraw/style conversion, not a resize, posterize or pixel filter.
- Preserve all 48 frame meanings, row order, character identity, silhouette, palette identity, props, orientation and animation progression.
- Keep at least 6 transparent pixels on every frame edge.
- Never modify or overwrite source HD assets.

The uploaded rooster example is the visual style/layout reference for this second workflow. Its canvas dimensions do not override the 64x64-per-frame target.

## Build a conversion queue

From the repository root:

```bash
python tools/pixelcraft/prepare_pixel_batch.py --source-dir Minimon --target-dir Pixcelmon --out-dir build/pixelcraft
```

This writes a JSON queue (including the per-character redraw prompt) and a CSV status list. It skips same-named Pixel outputs already present. It does not fabricate images or alter source assets.

## QC

Install Pillow:

```bash
python -m pip install Pillow
```

Validate a new 300px master:

```bash
python tools/pixelcraft/qc_sprite.py --profile hd-new --sheet Minimon/NewCharacter.png --avatar Minimon/NewCharacter_avatar.png --report build/NewCharacter_qc.json
```

Validate a 64px Pixel sheet:

```bash
python tools/pixelcraft/qc_sprite.py --profile pixel-64 --sheet Pixcelmon/Bambi.png --report build/Bambi_pixel_qc.json
```

| Profile | Frame | Grid | Canvas |
|---|---:|---:|---:|
| `hd-new` | 300x300 | 8x6 | 2400x1800 |
| `pixel-64` | 64x64 | 8x6 | 512x384 |

QC verifies file format/mode, exact canvas, 48 non-empty frames, duplicates, true transparency and 6px alpha-content margins. Visible-height ratio is a warning only. Visual fidelity, pixel-art quality, animation continuity, frame semantics and unwanted artefacts still require frame-by-frame review.

## Upstream integration and limitations

Use upstream `SKILL.md`, `references/prompt-templates.md`, the appropriate style starter and mannequin catalog for generation. Upstream's archetypes are not Minimon's final output contract; the Minimon cell sizes above take precedence.

Nano Banana 3 generation itself runs in the connected image-generation surface / supported web relay. The local scripts prepare queues, assemble/check assets and do not claim to generate AI artwork offline.
\n## Legacy attack-row cleanup\n\nSome existing HD spritesheets may contain energy VFX in the Attack row. The Owner will correct these gradually. Do not bulk-edit, auto-correct, overwrite or delete legacy spritesheets. Any newly generated spritesheet must comply with the mandatory instrument-only Attack rule from its first generation. Pixel conversions must preserve the approved/corrected source and must not introduce energy VFX.\n