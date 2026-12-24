# ChatGPT workflow — Minimon Pixel / HD Cartoon

This workflow supports two separate production tasks. The two tasks share character consistency rules and QC but have different output dimensions.

## Workflow A — create a new character

- Use an approved concept/reference.
- Select HD Cartoon or True Pixel Art.
- Output 8x6, each frame 300x300, canvas 2400x1800 PNG RGBA.
- Draw on true alpha from the first pass; minimum 6px transparent safe margin per cell.
- Preserve consistent proportions, silhouette, scale and ground anchor.
- Produce six Minimon animation rows: Front Idle, Running Right, Back View, Attack Right, Hurt Right, Faint/Knockout.
- **Mandatory Attack row:** show the character holding the instrument, swinging/striking with the instrument, and playing the instrument. Absolutely no energy beams, projectiles, energy waves, auras, magical effects or attack VFX. This overrides upstream generic attack prompts.
- Produce a separate 128x128 RGBA avatar with gold rounded-square border.
- Keep the 300x300 master unchanged. The Owner manually resizes it to 256x256 per frame for game import.

## Workflow B — convert existing Minimon HD sheets to Pixel Art

- Read source sheets from `Minimon/`.
- Create same-named outputs in the existing `Pixcelmon/` directory.
- Use the source sheet as the sole design and animation reference.
- AI redraw every frame in true pixel art; never just resize, posterize, blur or pixel-filter the HD image.
- Preserve 8x6 order, all 48 frame meanings, silhouette, identity, props, facing and animation progression. For the Attack row, use the approved/corrected instrument-only poses; never add energy or magical VFX.
- Output exactly 64x64 per frame; canvas 512x384 PNG RGBA.
- Draw on true alpha and keep at least 6px safe margin on every edge of every cell.
- Do not change, overwrite or delete the HD source.
- Do not rename files; same basename is required.

## Shared review gate

1. Confirm concept/source and style.
2. Generate a small pilot where feasible and get Owner approval.
3. Process the full animation only after the pilot matches the reference.
4. Inspect all 48 frames individually; check continuity, duplicates, drift, clipping and pixel clusters.
5. Run the matching QC profile: `hd-new` or `pixel-64`.
6. Fix all failures and rerun QC. Automated QC does not replace visual review.

## Pixel Art vs HD Cartoon

- Pixel Art: deliberate pixel clusters, controlled palette, crisp pixel edges, no accidental antialiasing or resampling blur.
- HD Cartoon: clean raster linework, smooth controlled edges, painterly/high-resolution shading; do not pixelate or force a low-resolution archetype.
- Both styles share character identity rules but not the same frame-size profile.

## Handoff

For new characters, provide the 2400x1800 master, separate avatar and QC report.
For existing-sheet conversions, provide the 512x384 Pixel sheet and QC report, keeping the HD source untouched.
If image generation or exact-file validation cannot be performed, state the limitation rather than claiming a pass.
\n## Legacy sheets\n\nExisting spritesheets that already contain Attack-row energy effects are legacy assets. The Owner will repair them gradually. Do not modify or overwrite legacy files as part of batch conversion. All new sheets must obey the instrument-only Attack rule.\n