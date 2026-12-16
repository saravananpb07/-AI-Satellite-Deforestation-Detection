# Phase H2.1 – `LOSS-0008` Candidate Context & Edge Assessment

- **Candidate:** `LOSS-0008` (`148` px, `104`-px contiguous core, `rows 28..40`, `cols 431..453` in `540 × 512` grid)
- **Base Tile (`base_ne`, `(28, 256)`):** Candidate sits at `local_rows = 0..12` (`north_margin = 0` px — on the tile top edge).
- **Northern Tile (`north_e`, `(0, 256)`):** Candidate sits at `local_rows = 28..40`, `local_cols = 175..197` (`28` px north, `215` px south, `175` px west, `58` px east).
- **Assessment:** The `104`-px core and all `148` pixels are completely enclosed inside `north_e` with `≥ 28` pixels of context on all four sides (`≥ 256 m`). Using **Strategy B (Central-Seam Crop: `rows 0..141` from North tiles, `142..539` from Base tiles)** eliminates tile-edge artifacts at `LOSS-0008`, while **Strategy A** can be retained alongside it for 1:1 Phase F/G baseline comparison.
