# Phase H1 – Acquisition Grid Compatibility Plan

- **Recommended Fixed Grid:** `512 × 540` (`EPSG:4326`, `res = 8.333333333333333e-05` deg, `+28` pixel rows north = `~256 m` buffer)
- **Bounds (`EPSG:4326`):** `West = 76.478666666667`, `South = 11.478666666667`, `East = 76.521333333333`, `North = 11.523666666667`
- **Bands & Scaling:** `B04, B03, B02, B08` (`uint16`, scale `0.0001`) + `SCL` (`uint16` categorical `0..11`).
- **Alignment with 2020 & 2021 Phase F Rasters:** Because the `28`-row northern expansion is snapped to the exact `1/12000°` pixel grid, rows `28..539` of future `2022/2025/2026` rasters align **1:1 pixel-for-pixel** with rows `0..511` of the existing `2020-01-22` and `2021-02-02` Phase F GeoTIFFs — requiring **zero resampling** on the overlapping `512 × 512` region.
- **Note on U-Net `256 × 256` Tiling:** For `512 × 540`, inference can either run on the overlapping `512 × 512` subgrid (`rows 28..539`) for 1:1 2020–2026 comparison or tile with a `256 × 256` northern crop (`rows 0..255`) to inspect northern context.
