# Upstream dependency record

- Repository: https://github.com/cayden970207/nb3-pixel-character-craft
- Upstream skill: `SKILL.md`, currently describing V3.
- Integration method: documented external dependency; no upstream code or starter art copied into Minimon.
- Required before vendoring: inspect upstream LICENSE and all asset/template licenses, pin a commit SHA, and record provenance.
- Minimon overrides: 8x6 grid, 300x300 cells, 2400x1800 canvas, RGBA alpha, 6px safe margin, separate 128x128 avatar, six Minimon animation rows.
- Upstream chroma-key extraction is not accepted as the final Minimon transparency method.

## Upstream license observed

The upstream `LICENSE` describes a dual license:
- `mannequins/` and `samples/`: CC0 1.0 Universal.
- `tools/`, `viewer/` and Markdown documentation: MIT License, with copyright and permission notice required in copies/substantial portions.

This integration currently links to upstream and does not copy its code or assets. If selected upstream files
are vendored later, preserve the MIT notice where applicable and record exact source paths and commit SHA.
