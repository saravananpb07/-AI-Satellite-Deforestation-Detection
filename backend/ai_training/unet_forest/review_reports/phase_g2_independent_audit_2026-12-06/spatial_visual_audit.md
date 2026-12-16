# Verification H — Spatial and Visual Audit

All 8 required audit visualizations were generated in `visualizations/` from the untouched Phase F GeoTIFFs and Phase G probability/mask GeoTIFFs:
1. `01_source_rgb_2020.png` — `2020-01-22` RGB (`512 × 512`)
2. `02_source_rgb_2021.png` — `2021-02-02` RGB (`512 × 512`)
3. `03_forest_prob_2020.png` — `2020-01-22` U-Net probability map (masked outside `SCL ∈ {4,5,6}`)
4. `04_forest_prob_2021.png` — `2021-02-02` U-Net probability map (masked outside `SCL ∈ {4,5,6}`)
5. `05_common_valid_mask.png` — Common valid-pixel intersection (`259,486` px)
6. `06_forest_transition_map.png` — 2×2 transition map (Green=Stable Forest, Red=Loss, Cyan=Gain, Slate=Stable Non-Forest, Gray=Excluded)
7. `07_loss_0008_overlay.png` — `LOSS-0008` 3-panel comparison (`2020` RGB | `2021` RGB + yellow boundary | Loss overlay, showing contiguous `104`-px clearing core)
8. `08_loss_0526_overlay.png` — `LOSS-0526` 3-panel comparison (showing intact canopy inside yellow boundary on `2021-02-02`)
