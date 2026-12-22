# Stage 2G Phase A — SCL-only raster validation preflight

## Status and scope

**Phase A complete. No raster content was accessed.** This report proposes a tightly capped, SCL-only validation for the exact Bastar Earth Search C1 item. Phase B is not approved by this report and must not begin without the user's separate explicit approval.

Target observation:

- Collection: `sentinel-2-c1-l2a`
- Item: `S2B_T44QNG_20210224T050117_L2A`
- Product: `S2B_MSIL2A_20210224T045759_N0500_R119_T44QNG_20230603T034756.SAFE`
- Tile: `T44QNG`; expected CRS: EPSG:32644
- Region description: Bastar, Chhattisgarh; a precise AOI polygon was not supplied. The proposed sample covers the COG tile footprint, not an asserted administrative Bastar boundary.
- Permitted Phase B assets: B02, B03, B04, B08, and SCL only. `CLD_20m` and all other assets are excluded.

## Phase A checks from existing records

| Check | Result | Evidence |
|---|---|---|
| Exact item and product identity | **PASS** | Stage 2D and the exact-asset matrix identify the Bastar C1 item and matching N0500 SAFE product URI. |
| Exact five asset URLs | **PASS** | Listed in `asset_and_access_manifest.csv`; taken from the Bastar row for the `e84-earth-search-sentinel-data` C1 COG item. |
| Same-observation SCL | **PASS** | The SCL URL is an asset of the exact item, with the same item-key prefix as the four bands. |
| Existing metadata | **PASS, based on prior Stage 2D raster metadata** | All five were decoded in bounded windows in Stage 2D. Bands are 10 m, 10980 × 10980, `uint16`, nodata 0; SCL is 20 m, 5490 × 5490, `uint8`, nodata 0. All are EPSG:32644 and share aligned origins/extents. |
| Provider's prior range behavior | **PASS, historical evidence only** | Stage 2D/2E accepted only HTTP 206 responses with matching `Content-Range` and `Content-Length`; redirects were disabled. This does not guarantee future requests will behave the same. |
| Requester-pays / authentication | **PASS, based on prior metadata and access record** | C1 item metadata says `storage:requester_pays=false`; prior bounded reads did not require authentication or encounter payment. Re-check each response during any future approved read and stop if that changes. |
| Existing SCL evidence | **Window-limited** | Stage 2E center sample: 256/256 SCL pixels valid; classes 4=2 and 5=254. This is not a scene-wide statistic. |
| Full-observation statistics under this proposal | **NOT PLANNED** | A full scan could stream COG blocks without storing complete files, but would access all or most pixel blocks and can approach a complete source-asset transfer. That exceeds this distributed-sample plan and its byte caps. |

## Frozen dataset settings reviewed

- Dataset folder: `dataset_v2_spatial_buffer_256px`. Its `split_report.json` records 256 × 256 patches, stride 256, a 256-pixel spatial buffer, corrected training/validation counts, and a validation region at 76.5–77.0°E, 11.0–11.5°N.
- The project configuration identifies the four-band order as B04, B03, B02, B08; patch size 256; reflectance scale 0.0001; nodata 0; and `cloud_mask.available=false` with nodata-only validity semantics.
- `prepare_dataset.py` uses a 90% minimum valid fraction for retained patches. Phase B should apply this existing criterion only as a read-only candidate-patch screen; it must not alter or recreate dataset shards.
- The frozen `normalization.json` is at the workspace root (`D:\Deforestation\backend\ai_training\unet_forest\normalization.json`), not inside the dataset folder, and is the file named by `training_config.json`. It records reflectance scale 0.0001, ImageNet RGB statistics, and NIR mean 0.27475208745992935 / standard deviation 0.046997919360242356 from 106,954,580 valid training pixels. It is not to be recomputed or modified.
- **Radiometry compatibility risk for later model use:** Stage 2D's C1 asset metadata reports scale 0.0001 and offset -0.1 for the reflectance bands, while the existing normalization implementation scales stored DNs by 0.0001 without applying a band offset. Phase B's planned validity/SCL counts do not need reflectance normalization. Before any later model input or dataset creation, reconcile the product's radiometric encoding with the frozen training pipeline without changing the saved statistics.
- Existing split metadata is in geographic coordinates far from the Bastar tile. Exact nonintersection should still be checked in a common CRS against the item footprint before interpreting patch locations as independent. The existing South India WorldCover tile is not a Bastar target-label source.

## Proposed Phase B method

1. Use only the five exact HTTPS COG URLs in `asset_and_access_manifest.csv`; do not query or open `CLD_20m`, any other date/region, or any SAFE archive.
2. Use a strict in-memory range opener for Rasterio/GDAL COG window reads. Disable redirects, unbounded reads, GDAL disk cache, and PAM sidecars; use `Accept-Encoding: identity`.
3. Use a spatially stratified sample of at most 16 non-overlapping 256 × 256 image windows aligned to the existing 256-pixel patch lattice, distributed across a 4 × 4 grid of strata over the full item footprint. Read the corresponding 128 × 128 SCL window for each image window. A fixed, recorded seed should select one lattice window within each stratum.
4. Accept a byte response only when it is HTTP 206, the requested range is no more than 1 MiB, `Content-Range` exactly matches the request and identifies the expected object size, and `Content-Length` equals the requested range length. Stop on any 200 response, ignored range, redirect, authentication/payment response, or limit breach.
5. Read each image band and SCL in bounded windows; calculate statistics from returned arrays in memory only. Do not save image buffers, masks, or candidate patches to disk. Record actual bytes and request counts per asset and window.
6. Preserve SCL categories. Exclude classes 0, 1, 2, 3, 7, 8, 9, 10, and 11 from the clear-eligible set; retain 4, 5, and 6 as clear candidates and report water separately. Treat class 2 as baseline-sensitive/ambiguous and class 7 as unclassified. Use nearest-neighbour only if mapping categorical 20 m SCL values onto the 10 m image grid; do not bilinearly/cubically interpolate class codes.
7. Compare per-band nodata validity with SCL validity for the same ground windows. Report SCL histograms at native 20 m, image/common validity on the image grid, and whether the 90% existing valid-pixel threshold is met for each sampled candidate window.

## What this can establish

Within the sample and limits, Phase B can report measured SCL class distributions, band/common validity, alignment in inspected windows, and candidate-window eligibility. Any aggregate across the 16 windows is a **stratified sample estimate**, not a full-tile statistic. The plan does not justify an exact scene-wide clear percentage or patch count.

The proposed access list contains no WorldCover asset, and the project's existing WorldCover source is for a different area. Therefore forest/non-forest target-label percentages, label alignment, and class balance for Bastar must be **UNKNOWN** under the current scope. Do not use SCL classes 4/5 as substitute forest labels. A Bastar WorldCover read would require a separately defined and approved asset scope.

## Remaining uncertainties / stop conditions

- No Bastar AOI boundary was supplied; the sampling frame is the complete COG tile footprint, not a district boundary.
- Sixteen windows are a small sample. If a byte/request cap prevents the planned coverage, report the actual number/windows and mark unsupported statistics UNKNOWN; never increase limits automatically.
- Stage 2D/2E historical range behavior is not a guarantee of current endpoint behavior.
- Patch-level forest/non-forest distribution cannot be measured without matching Bastar labels.
- C1 reflectance scale/offset metadata must be reconciled with the frozen training preprocessing before any future model input; Phase B does not perform that processing.
- No full observation scan, complete asset transfer, patch creation, dataset mutation, training, or inference is in this plan.

See `sampling_and_storage_budget.json` for hard caps and `stage2g_approval_required.md` for the requested decision.
