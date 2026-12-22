# Independent geographic test-area recommendations

Review date: 2026-12-03

## Existing geography and separation

The current 2021 train/validation source is the N11E076 one-degree tile: longitude 76-77 E, latitude 11-12 N. The corrected split keeps validation in the southeast part of that tile and excludes a 256-pixel spatial buffer. The candidate windows below are geographically separate from that entire source tile, not merely from its validation rectangle.

The local source-data directory has no Sentinel-2 or WorldCover raster for either candidate area. Candidate tile names below use the project's one-degree `NxxExxx` geographic naming convention; they are not Sentinel-2 MGRS tile identifiers.

## Candidates

| Priority | Candidate window (WGS84) | Rationale | Risks / pre-acquisition checks |
|---|---|---|---|
| 1 | Bastar region, Chhattisgarh; approximately 19-20 N, 82-83 E (`N19E082`) | Geographically far from the Western Ghats training tile and represents central Indian tropical/dry-deciduous forest conditions. A full non-overlapping one-degree window is available for a spatially independent test. | Confirm the exact Sentinel footprint and sufficient WorldCover class-10 coverage. Check 2021 cloud-free observation count and ensure the window is not mostly non-forest or outside common coverage. |
| 2 | Eastern Arunachal Pradesh foothills; approximately 27-28 N, 92-93 E (`N27E092`) | A distant eastern Himalayan/foothill forest regime provides a useful ecological and topographic domain-shift test. It is far from all current train/validation geography. | Cloud and terrain-shadow burden may be high; verify usable clear-pixel coverage and candidate-window class-10 density before selecting it. |

These are recommendations, not verified acquisitions. No geographic raster was downloaded or inspected for class fractions, exact scene availability, cloud coverage, or boundary clipping. Confirm both WorldCover v200 coverage and Sentinel-2 2021 scene availability in the chosen exact windows before committing to one. If both pass, retain one as the independent test geography and keep the other unused as a future external validation option.

## Label interpretation

ESA WorldCover 2021 v200 is a global 10 m land-cover product; class 10 is Tree cover. It is a consistent reference product, not field-verified ground truth. Its map production uses satellite observations, so report its known limitations and avoid claiming fully independent field truth. Preserve the original categorical values and create a binary target only by `class == 10`; do not relabel other classes as tree cover.

## Sources

- [ESA WorldCover 2021 v200 catalog](https://developers.google.com/earth-engine/datasets/catalog/ESA_WorldCover_v200)
- Existing source metadata: `backend/ai_training/source_data/sentinel2_rgbnir_2021_N11E076.tif`, `worldcover_2021_N09E075.tif`, and `dataset_v2_spatial_buffer_256px/split_report.json`.

No candidate test data was downloaded, added to a split, or used for training or validation.
