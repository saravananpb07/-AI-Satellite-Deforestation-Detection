# Phase H2.1 – Overlap Analysis (`540 × 512` Grid)

- **Total Pixels:** `276,480` (`540 × 512`)
- **Uncovered Pixels:** **`0`** (`100.0%` coverage)
- **Covered Once (`159,744` px):** Rows `0..27` (`14,336` px, Northern tiles `(0,0)` & `(0,256)`) and Rows `256..539` (`145,408` px, Base tiles `(28,0)/(28,256)` & `(284,0)/(284,256)`).
- **Covered Twice (`116,736` px):** Rows `28..255` (`228 × 512`) — exact overlap between `north_w`/`base_nw` (`58,368` px) and `north_e`/`base_ne` (`58,368` px).
- **Candidate (`LOSS-0008`, rows `28..40`, cols `431..453`):**
  - Inside `base_ne` `(28, 256)`: `local_rows = 0..12` (`north_margin_px = 0` — sits on top tile edge).
  - Inside `north_e` `(0, 256)`: `local_rows = 28..40` (`north_margin_px = 28`, `south_margin = 215`, `west_margin = 175`, `east_margin = 58`).
