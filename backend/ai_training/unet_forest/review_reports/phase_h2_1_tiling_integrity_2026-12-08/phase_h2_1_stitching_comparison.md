# Phase H2.1 – Stitching Strategy Comparison

| Strategy | Coverage | Duplicate Handling | Boundary Artifacts at `LOSS-0008` | Phase F/G Alignment (`rows 28..539`) | Recommendation |
| --- | --- | --- | --- | --- | --- |
| **A. Direct Base-Priority** (`rows 28..539` from Base; `0..27` from North) | `100%` | Deterministic overwrite | `LOSS-0008` uses `base_ne` (`local_row 0`, no north context) | **100% identical** to Phase F/G | Use as **Phase F/G baseline-exact** reference |
| **B. Central-Seam Crop** (`rows 0..141` from North; `142..539` from Base) | `100%` | Exact single-tile assignment | `LOSS-0008` (`rows 28..40`) evaluated with `28` px north context in `north_e` | Differs only in `rows 28..141` due to seam shift | **Recommended** for context-aware candidate evaluation |
| **C. Weighted Blending** (average across `rows 28..255`) | `100%` | Equal `0.5/0.5` weight | Smooths seam at `row 28`, mixes `0`-margin & `28`-margin | Slightly alters `rows 28..255` | Optional sensitivity check |
| **D. 128-px Stride Layout** (12+ tiles) | `100%` | Overlap averaging | Minimal edge artifacts | Doubles inference tiles | Unnecessary vs. B |
