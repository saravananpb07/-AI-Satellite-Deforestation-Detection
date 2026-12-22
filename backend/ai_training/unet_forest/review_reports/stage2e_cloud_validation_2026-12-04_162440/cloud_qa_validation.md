# Stage 2E — Bastar Cloud QA and Clear-Pixel Validation

Date: 2026-12-04  
Observation: `S2B_T44QNG_20210224T050117_L2A`  
Source product: `S2B_MSIL2A_20210224T045759_N0500_R119_T44QNG_20230603T034756.SAFE`  
Tile / CRS: `T44QNG` / EPSG:32644

## Executive decision

| Check | Result | Evidence |
|---|---|---|
| Approved observation and asset identity | **PASS** | Only the six URLs in the approved Bastar C1 manifest row were used. The C1 item `s2:product_uri` matches the specified N0500 SAFE product. |
| Bounded range access | **PASS** for completed CLD and SCL reads; **UNKNOWN** for exact B02 transfer accounting | CLD: 38,137 bytes across 276 validated HTTP 206 ranges. SCL center window: 37,947 bytes across 121 validated HTTP 206 ranges. A separate B02 sample stopped at its 5 MiB guard; its exact counter was not emitted. |
| Raster alignment | **PASS** | All six COGs have EPSG:32644 and the same upper-left origin and extent. Spectral imagery is 10 m; SCL and CLD are 20 m and have the expected 2:1 grid relationship. |
| SCL cloud/shadow screening | **PASS, window-limited** | In the matched 320 m × 320 m center window, all 256 SCL pixels are valid: class 4=2, class 5=254, and no cloud or cloud-shadow classes. |
| CLD_20m usable cloud-probability samples | **UNKNOWN / not demonstrated** | Across 34 distributed 16×16 windows (8,704 pixels), 8,703 values were declared nodata 0 and one valid sample had value 1. No scale, threshold, or zero/nodata semantics are documented in the inspected provider metadata. |
| CLD_20m equivalence to ESA MSK_CLDPRB | **UNKNOWN** | No authoritative mapping or pixel-level comparison with the original ESA quality layer was established. |
| Scene-wide clear percentage or patch yield | **UNKNOWN** | Small-window measurements are not representative of the tile or AOI; no scene-wide processing or patch extraction was performed. |

## Scope and safeguards

Only the exact Bastar observation and its approved C1 assets were considered. No other observation or region was accessed. All HTTP reads were range-limited, redirects were disabled, only HTTP 206 responses with matching `Content-Range` and `Content-Length` were accepted, and raster bytes were not persisted. No complete raster, SAFE archive, patch, dataset, model, or application file was created or modified. No package was installed and no training or inference was run.

The matched center window is:

- B02/B03/B04/B08: `col=5480,row=5480,width=32,height=32` at 10 m.
- SCL/CLD_20m: `col=2740,row=2740,width=16,height=16` at 20 m.
- Same approximately 320 m × 320 m footprint, starting near easting 554,780 m / northing 2,145,220 m.

The distributed CLD survey reused two sets of small 20 m windows: a 3×3 grid at row/column coordinates `[512, 2740, 4500]`, and a 5×5 grid at `[256, 1350, 2450, 3550, 4650]`. These are 34 distinct windows, or 8,704 sampled pixels. They are samples, not a scan of the full tile.

## Measured results

### Matched center window

Stage 2D's exact same 10 m center windows had stored-value minima above nodata 0 for each band, so all 1,024 pixels in each band were valid in that sample. The 20 m SCL window was read and counted during this stage:

| Layer | Sample pixels | Valid | Nodata | Observed values |
|---|---:|---:|---:|---|
| B02 | 1,024 | 1,024 | 0 | stored DN 1393–2176 |
| B03 | 1,024 | 1,024 | 0 | stored DN 1487–2560 |
| B04 | 1,024 | 1,024 | 0 | stored DN 1513–3114 |
| B08 | 1,024 | 1,024 | 0 | stored DN 2579–4331 |
| SCL | 256 | 256 | 0 | class 4=2; class 5=254 |
| CLD_20m | 256 | 0 | 256 | all values 0, declared nodata |

The 10 m imagery therefore has 256 common valid 20 m footprints across all four bands, and SCL is valid over all 256. The six-layer common valid footprint is **0/256** in this center window because CLD_20m is nodata throughout. This is a QA-data availability failure for that window, not a geometric misalignment.

### Distributed CLD windows

Across all 34 windows, 1 of 8,704 cells was non-nodata (0.01149%); its stored value was 1. The other 8,703 cells were zero and match the declared nodata value. The non-nodata pixel was in window `col=3550,row=256,width=16,height=16` (`g14`), where 1/256 cells had value 1.

The CLD reads received 15,312 bytes in the first batch and 22,825 bytes in the second, for **38,137 bytes total** (276 range requests). Every completed request returned HTTP 206 with a matching range and length. The asset's advertised size is 103,152 bytes. The one observed value is reported as a stored value only; it is not interpreted as 1 percent or as a cloud threshold.

The center SCL read received **37,947 bytes** across 121 requests, all HTTP 206 with validated ranges. The requested window decoded successfully. The total is below the 1 MiB per-asset cap used for this SCL read, and far below its 3,328,046-byte object size.

### SCL-based clear-pixel result

For the matched center window only, 256/256 valid SCL pixels are classes 4 (vegetation) or 5 (not vegetated). No class 3 cloud shadow or classes 8–10 cloud/cirrus labels occur. Thus:

- SCL-classified cloud/shadow-free pixels: **256/256 valid pixels (100%)**.
- SCL-classified cloud/shadow-free pixels: **256/256 total sampled pixels (100%)**.
- CLD-derived clear pixels: **UNKNOWN**; the CLD layer is nodata in this window and its semantics are unresolved.

“SCL-classified cloud/shadow-free” is a categorical interpretation for this single observation and sample window, not ground-truth proof of clear sky, an annual cloud-quality estimate, or a scene-wide percentage.

## Bounded-read accounting limitation

A separate B02 attempt began reading five distributed windows but stopped when the strict per-asset 5 MiB guard refused the next range chunk while Rasterio was decoding the `g55` window. The guard prevents the received total from exceeding 5 MiB; the runner did not emit its final byte/request counters before raising. Therefore the exact B02 bytes and per-window results from that attempt are **UNKNOWN** and are not used in the statistics. No further B02 requests were made. Its full object is 209,824,302 bytes, so this failed bounded attempt was not a full-asset retrieval.

Known Stage 2E range bytes are 38,137 for CLD_20m and 37,947 for SCL. The B02 attempt adds an unrecorded amount no greater than its 5 MiB cap; an exact aggregate for all Stage 2E requests cannot be stated.

## Patch-yield limitation

Each individual sampled window is only 32×32 pixels at 10 m (or 16×16 at 20 m), much smaller than a 256×256 10 m patch. The sampled windows therefore yield **zero complete 256×256 patch candidates from the sampled windows themselves**. This is not a scene-wide patch-yield estimate. Estimating usable patches requires an approved AOI-wide valid-data/cloud analysis, exact image/label alignment, and the project's spatial independence rules.

## Sources

- Prior controlled access record: `review_reports\stage2d_access_validation_2026-12-04_160703\stage2d_access_validation.md` and `per_asset_validation.csv`.
- Approved exact-asset record: `review_reports\exact_asset_access_comparison_2026-12-04_155521\asset_url_and_access_matrix.csv`.
- Earth Search C1 item: https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a/items/S2B_T44QNG_20210224T050117_L2A
- Copernicus Sentinel-2 processing and SCL documentation: https://sentiwiki.copernicus.eu/web/s2-processing
- Copernicus Sentinel-2 products documentation: https://sentiwiki.copernicus.eu/web/s2-products
