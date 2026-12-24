# Minimon Pixel Craft — NB3 integration

This folder is the Minimon-owned integration layer for
[cayden970207/nb3-pixel-character-craft](https://github.com/cayden970207/nb3-pixel-character-craft).
It does not vendor or overwrite the upstream project. Upstream scripts, mannequins and
starter assets remain a separately versioned dependency; Minimon-specific rules live here.

## Supported art styles

- `true-pixel-art`: use the upstream NB3 virtual-pixel workflow and extraction tools.
- `hd-cartoon`: use the same planning, pose/mannequin and frame-QC concepts, but do not
  apply pixel quantization or chroma-key assumptions. Preserve painterly raster edges.
- The style is selected per character/asset. Never silently restyle an existing character.

## Minimon output contract

| Item | Required |
|---|---|
| SpriteSheet | PNG, RGBA, 2400x1800 |
| Grid | 8 columns x 6 rows |
| Frame | 300x300 |
| Safe area | At least 6 transparent pixels on all four sides |
| Background | True alpha from creation; no checkerboard or chroma-key removal |
| Avatar | Separate PNG, 128x128 RGBA, gold rounded-square border |
| Character scale | Target visible height about 70% of frame; keep scale consistent |
| Animation rows | Front Idle, Running Right, Back View, Attack Right, Hurt Right, Faint/Knockout |

The Minimon production profile intentionally overrides upstream archetype cell sizes.
Do not export 32/48/64/128px upstream sheets directly as final Minimon sheets.

## Animation policy

- Every cell is a meaningful pose; do not duplicate frames to fill the grid.
- Keep the character's feet/ground anchor and overall scale stable across a row.
- Attack row: character pose and body movement only. No energy beam, projectile, aura or
  attack VFX unless the Owner explicitly asks for them.
- Hurt row: show the character being hit while moving/facing right, then recoil/recover.
- Faint/Knockout row: keep the character oriented to the right through collapse and faint.
- Mirror only when the design is symmetric and the Owner accepts mirroring.
- Keep VFX in their own VFX asset when a separate effect is requested.

## Upstream NB3 workflow mapping

1. Read upstream `SKILL.md`, `references/prompt-templates.md`, starter catalog and the
   matching mannequin catalog before generating.
2. Select style, perspective, archetype/species, reference source and animation scope.
3. Generate and obtain Owner approval for the character design master and one pilot direction.
4. Only after approval, generate the remaining directions/cycles.
5. Extract upstream cards using the upstream native-pitch extractor. Do not use its chroma
   key as the Minimon final transparency pipeline.
6. Adapt/extract source poses into the Minimon 300px cell contract without non-uniform scaling.
7. Assemble 8x6 at 2400x1800; retain one complete pose per cell.
8. Run Minimon QC. Fix all failures and rerun QC before publishing.

## Install / use

Clone the upstream repository separately (do not copy its installed skill into this repo):

```bash
git clone https://github.com/cayden970207/nb3-pixel-character-craft.git ../nb3-pixel-character-craft
python -m pip install Pillow
python tools/pixelcraft/qc_sprite.py --sheet path/to/Character.png --avatar path/to/Character_avatar.png --report build/Character_qc.json
```

Run only the sprite sheet check when no avatar is ready:

```bash
python tools/pixelcraft/qc_sprite.py --sheet path/to/Character.png
```

Exit codes: 0 PASS, 1 QC failure, 2 runtime/usage error.

## QC limits

The validator checks PNG/RGBA, exact canvas/grid/frame dimensions, non-empty cells,
duplicate frames, true transparent pixels, and per-frame 6px alpha-content margins.
It reports visible-height ratios as warnings because special poses (jump, fall, attack)
can legitimately vary. It cannot prove visual identity, animation smoothness, absence
of semantic VFX, gold border appearance, or absence of subtle deformation; these still
require visual frame-by-frame review.

## ChatGPT production prompt contract

When starting a new Minimon asset task, use this compact brief:

- State the character and approved concept/reference.
- Select `true-pixel-art` or `hd-cartoon`.
- State the exact Minimon 8x6 / 300px / 2400x1800 output.
- Require true RGBA alpha from the first drawing pass.
- Require 6px safe margins, consistent scale and ground anchor.
- Specify the six animation rows and meaningful frame progression.
- Explicitly exclude attack-row energy VFX unless requested.
- Produce a separate 128x128 avatar.
- Inspect every frame and run the local QC script before calling it final.

Never claim automated QC proves visual quality. Report technical checks and visual checks separately.
