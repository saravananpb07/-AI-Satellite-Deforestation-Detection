# Phase 2 — Per-Pixel Cloud Quality and AOI Coverage

**Assessment date:** 2026-12-03  
**Project:** `D:\Deforestation`  
**Assessment scope:** Metadata and aggregate quality statistics only; no imagery or patch output.

## Executive result

**Bastar is the stronger candidate based on the selected, full-coverage 2021 observations tested here.** Its selected scene had **98.132969% combined-clear samples** on the 100 m statistics grid, compared with **80.327243%** for the selected Eastern Arunachal scene. Both product-footprint unions cover 100% of their AOIs, and the Statistics API reported no invalid `dataMask` samples inside either AOI at this grid.

This is a comparison of the best complete-tile, low-cloud-metadata acquisition group found for each region, not a complete per-pixel audit of all 2021 dates. Annual clear-scene frequencies, exact product-ID binding within the Statistics API, native-resolution QA percentages, and valid 256 × 256 patch yield remain **UNVERIFIED**. Bastar is therefore the recommended test-area candidate, but the current acquisition implementation is **not yet ready for a reproducible exact-product image pull**.

## Verification status

| Result | Classification | Evidence / limitation |
|---|---|---|
| Existing Copernicus OAuth | **VERIFIED** | Existing configured credentials were used in memory; token endpoint HTTP 200, 1,800-second expiry. No credential or token values printed or written. |
| 2021 catalogue/product records | **VERIFIED** | Official OData catalogue; explicit `[2021-01-01, 2022-01-01)` bounds. Selected IDs and metadata are in `selected_scene_manifest.csv`. |
| Selected product footprint union over each exact AOI | **VERIFIED** | Queried each selected group’s OData `GeoFootprint`; projected and unioned footprint polygons cover 100.0% of each AOI. |
| SCL, CLP, CLM at the selected acquisition time | **VERIFIED for the time-filtered L2A request** | Statistics endpoint HTTP 200 and non-missing classifications/flags. It filters by a one-second acquisition time window, but does not return/pin the source product IDs; exact product-version binding is **UNVERIFIED**. |
| B04/B03/B02/B08 provider support | **VERIFIED** | Sentinel-2 L2A provider documentation lists all four at 10 m. Per-product SAFE band-file integrity remains **UNVERIFIED**. |
| Per-pixel QA percentages | **VERIFIED at 100 m output spacing** | Nearest-neighbor resampling; percentages use `geometryPixelCount` as denominator. These are not native 10 m or 20 m pixel counts. |
| Annual per-pixel clear frequency | **UNVERIFIED** | Full-year catalogue counts are available, but only one selected acquisition per region received pixel-level statistics. |
| Valid 256 × 256 patch yield | **UNVERIFIED** | Aggregated statistics do not show where invalid/cloudy pixels cluster within patches. |

## AOIs and selected observations

The AOI boxes are in EPSG:4326, coordinates ordered west, south, east, north. Each rectangle edge was densified before projection to the local UTM CRS for the Statistical API request. The product footprints were queried separately from the statistics request.

| Region | Exact AOI | Statistics CRS | Selected acquisition | Platform / orbit | MGRS tiles in selected group | Footprint union |
|---|---|---|---|---|---|---:|
| Bastar | `82, 19, 83, 20` | EPSG:32644 | 2021-02-24 04:57:59.024 UTC | S2B / R119 | `44QNG`, `44QNH`, `44QPG`, `44QPH`, `44QQG`, `44QQH` | 100.0% |
| Eastern Arunachal | `92, 27, 93, 28` | EPSG:32647 | 2021-01-01 04:31:51.024 UTC | S2A / R133 | `46RCQ`, `46RCR`, `46RCS`, `46RDQ`, `46RDR`, `46RDS`, `46REQ`, `46RER`, `46RES` | 100.0% |

Each selected group contained a product for every MGRS identifier previously observed intersecting its candidate AOI. The union result is from product footprint geometry, not an assumption based on catalogue count. Exact product IDs, SAFE names, per-tile cloud metadata, acquisition timestamps, and footprint status are listed in `selected_scene_manifest.csv`.

The AOI-level Statistics API call used the same `sentinel-2-l2a` data type and a one-second `input.data.dataFilter.timeRange` beginning at the catalogue `ContentDate/Start`. The API’s aggregation interval was the corresponding full UTC day (`P1D`). It returned aggregate JSON, not imagery. Its response does not expose the product IDs selected internally, so the acquisition-time match is verified while exact source-product-version binding is not.

## Statistics method

- **Endpoint:** `https://sh.dataspace.copernicus.eu/statistics/v1`
- **Collection:** `sentinel-2-l2a`
- **Requests:** Two unique selected acquisition groups (the final figures use the corrected SCL mapping).
- **Output grid:** 100 m × 100 m in local UTM; `NEAREST` for both upsampling and downsampling.
- **Requested QA:** SCL, CLP, CLM, and `dataMask`.
- **Native layer resolution:** SCL 20 m; CLP and CLM 160 m. The 100 m output grid resamples these layers and therefore does not represent their full native spatial detail.
- **CLP threshold:** 102/255 (approximately 40%). CLM values follow the documented coding: 0 clear, 1 cloud, 255 missing/no data.
- **2021 SCL mapping:** 0 missing data; 1 saturated/defective; 2 dark/topographic shadow; 3 cloud shadow; 4 vegetation; 5 not vegetated; 6 water; 7 unclassified; 8/9 medium/high-probability cloud; 10 thin cirrus; 11 snow/ice. Class 2 was kept separate and excluded from the combined-clear rule because the selected acquisitions are from 2021.
- **Combined-clear rule:** `dataMask=1`, SCL in `{4,5,6}`, CLM=0, and CLP<102. Water is included if it meets the QA rule and is also reported separately. SCL classes 0, 1, 2, 3, 7, 8, 9, 10, and 11 are not counted as combined-clear.
- **Denominator:** The API returned `geometryPixelCount` for each request. It equaled `sampleCount - noDataCount` for both AOIs. Percentages below use this exact valid AOI grid-pixel count. `noDataCount` includes the statistics request’s bounding rectangle outside the polygon; it is not misreported as AOI invalid coverage.

## AOI-level pixel statistics

All counts and percentages are measured at the 100 m output grid. Class percentages use `geometryPixelCount` as the denominator.

| Metric | Bastar | Eastern Arunachal |
|---|---:|---:|
| `geometryPixelCount` / valid AOI samples | 1,163,505 | 1,107,496 |
| Invalid / no-data pixels inside AOI (`geometryPixelCount - valid samples`) | 0 (0.000000%) | 0 (0.000000%) |
| Combined clear: SCL 4/5/6 + CLM clear + CLP < 40% | 1,141,782 (**98.132969%**) | 889,621 (**80.327243%**) |
| SCL vegetation/not-vegetated (4/5) | 1,128,901 (97.025883%) | 897,330 (81.023317%) |
| SCL cloud (8/9) | 0 (0.000000%) | 2,684 (0.242349%) |
| SCL cirrus (10) | 2 (0.000172%) | 0 (0.000000%) |
| SCL cloud shadow (3) | 0 (0.000000%) | 749 (0.067630%) |
| SCL dark/topographic shadow (2) | 1,700 (0.146110%) | 132,462 (11.960495%) |
| SCL snow/ice (11) | 0 (0.000000%) | 72,160 (6.515599%) |
| SCL water (6) | 12,889 (1.107773%) | 1,772 (0.160001%) |
| SCL saturated/defective (1) | 0 (0.000000%) | 0 (0.000000%) |
| SCL unclassified (7) | 20,013 (1.720061%) | 339 (0.030610%) |
| SCL missing/no-data class (0), within valid samples | 0 (0.000000%) | 0 (0.000000%) |
| CLM cloud flag (1) | 0 (0.000000%) | 6,528 (0.589438%) |
| CLM missing/no-data flag (255) | 0 (0.000000%) | 0 (0.000000%) |
| CLP at or above 40% | 10 (0.000859%) | 12,187 (1.100410%) |

The SCL classes form an exclusive partition of the valid AOI samples. CLM, CLP, and combined-clear flags are separate QA tests and may overlap the SCL categories. The bounding-box `sampleCount` / `noDataCount` were respectively 1,181,844 / 18,339 for Bastar and 1,222,200 / 114,704 for Eastern Arunachal; those counts include pixels outside the AOI geometry. The API’s geometry count establishes zero data-mask-invalid pixels inside the requested AOI at this 100 m grid, but does not establish native 10 m validity.

## Annual temporal context

The catalogue contains 73 acquisition/orbit groups for Bastar (2021-01-05 through 2021-12-31) and 146 for Eastern Arunachal (2021-01-01 through 2021-12-29). By month, unique groups were:

| Month | Bastar groups | Eastern Arunachal groups |
|---|---:|---:|
| Jan | 6 | 13 |
| Feb | 5 | 11 |
| Mar | 7 | 12 |
| Apr | 6 | 12 |
| May | 6 | 13 |
| Jun | 6 | 12 |
| Jul | 6 | 12 |
| Aug | 6 | 13 |
| Sep | 6 | 12 |
| Oct | 6 | 12 |
| Nov | 6 | 12 |
| Dec | 7 | 12 |

All 73 Bastar groups contain product records for all six AOI-intersecting MGRS identifiers; 73 of 146 Eastern Arunachal groups contain all nine. This is a catalogue-product completeness indicator, not a footprint-union check for every date. Recounting `scene_metadata_summary.csv` by acquisition/orbit and requiring the maximum tile `cloudCover <=20%` gives 20 groups for Bastar and 5 for Eastern Arunachal. The Eastern Arunachal recount differs from the earlier narrative figure of 7; this report uses the source-CSV-derived result. These are still tile-metadata filters, not annual clear-pixel observations. The per-pixel results above apply only to the selected date in each region.

## Independent-test suitability and decision

The existing 2021 source image is the four-band N11E076 raster. The training/validation split is within approximately `76–77°E, 11–12°N`, with validation at `76.5–77°E, 11–11.5°N` and a 256-pixel exclusion buffer. Both candidate AOIs are geographically separate from that source footprint, do not overlap its train or validation areas, and are independent of each other.

WorldCover 2021 v200 class-10 coverage previously measured in the exact AOIs is 29.14% for Bastar and 69.19% for Eastern Arunachal. Bastar offers a stronger class-composition shift between the two candidates and, in the selected observation, substantially higher combined-clear coverage. Eastern Arunachal’s selected scene has appreciable topographic-shadow and snow classes despite its very low tile-level cloud metadata.

**Recommendation: Bastar is the best independent-test candidate based on the evidence measured here.** The conclusion is strong for the selected acquisition pair, but does not prove that Bastar has better per-pixel QA on every 2021 date. The annual all-date clear frequency remains **UNVERIFIED**.

**Acquisition readiness: NOT READY for an exact, reproducible imagery pull.** The selected AOI/time/QA evidence is strong, but the existing Process API code filters by a whole day and does not pin the OData product IDs. Its four-band request also uses a 167 × 167 output for an approximately 5 km bbox rather than a verified 10 m grid. Per-product SAFE band files were not inspected.

Aggregate 100 m QA counts cannot determine spatial clustering at the 256 × 256 patch scale. The only supported patch figure is the previous geometric upper bound of 2,116 patch slots per AOI; actual valid patch yield is **UNVERIFIED**. For future test preparation, reuse the existing frozen `D:\Deforestation\backend\ai_training\unet_forest\normalization.json`; no test-region normalization was calculated or changed.

## Existing implementation references

- Copernicus OAuth and endpoints: `D:\Deforestation\backend\app\config\settings.py`, lines 59–61; token implementation in `D:\Deforestation\backend\app\services\satellite_service.py`, `get_token()`.
- Rolling search and cloud filter: `satellite_service.py`, lines 99–149.
- Date-wide RGB Process API request: `satellite_service.py`, lines 153–202.
- Four-band GeoTIFF request and 167 × 167 output: `satellite_service.py`, lines 232–280.
- Existing cloud-mask requirement: `D:\Deforestation\backend\ai_training\unet_forest\training_config.json`, `cloud_mask.required_source`.
- Existing grid and bands: `D:\Deforestation\backend\ai_training\unet_forest\preparation_report.json`.
- Existing split and buffer: `D:\Deforestation\backend\ai_training\unet_forest\dataset_v2_spatial_buffer_256px\split_report.json`.

## Sources

- Copernicus Data Space Statistical API: https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Statistical.html
- Statistical API examples and request format: https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Statistical/Examples.html
- Sentinel-2 L2A band and resolution reference: https://docs.sentinel-hub.com/api/latest/data/sentinel-2-l2a/
- Sentinel Hub cloud mask layer resolutions and CLM/CLP values: https://docs.sentinel-hub.com/api/latest/user-guides/cloud-masks/
- Sentinel-2 SCL class mapping: https://custom-scripts.sentinel-hub.com/custom-scripts/sentinel-2/scene-classification/
- Copernicus OData product metadata: https://documentation.dataspace.copernicus.eu/APIs/OData.html
- Product IDs and per-product metadata: `selected_scene_manifest.csv`
- Cross-checked QA statistics: `scene_quality_statistics.csv`
