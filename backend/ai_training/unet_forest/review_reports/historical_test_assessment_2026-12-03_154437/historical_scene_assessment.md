# Historical Sentinel-2 and Independent Test-Area Assessment

**Assessment date:** 2026-12-03  
**Project:** `D:\Deforestation`  
**Purpose:** Metadata discovery and candidate-area assessment only  
**Verdict:** Bastar is the provisional first-choice candidate. Actual imagery acquisition is not yet cleared because per-pixel cloud/QA yield and complete AOI coverage have not been verified.

## Scope and preservation

- Queried Sentinel-2 L2A catalogue metadata for the two specified geographic boxes, explicitly bounded to `[2021-01-01T00:00:00Z, 2022-01-01T00:00:00Z)`.
- Retrieved the `cloudCover` OData attribute for the matching product records.
- Read only the two corresponding WorldCover 2021 v200 AOI windows remotely from the public COGs to measure class proportions. No complete WorldCover raster or local raster copy was saved.
- No Sentinel-2 imagery was requested or downloaded. No dataset, normalization, model, backend, frontend, or configuration file was changed. No package was installed, and no training or inference was run.
- The prior OAuth success is documented in `review_reports\auth_check_2026-12-03_153728\authentication_report.md`. The successful metadata queries in this assessment used the public OData catalogue endpoint; no credential values or tokens were printed or saved.

## Search definition

| Candidate | Exact AOI bounds (EPSG:4326; west, south, east, north) | Sentinel-2 product search |
|---|---|---|
| Bastar, Chhattisgarh | `82.0, 19.0, 83.0, 20.0` | Collection `SENTINEL-2`; product names containing `MSIL2A_2021`; spatial intersection with the AOI; explicit 2021 date range |
| Eastern Arunachal Pradesh | `92.0, 27.0, 93.0, 28.0` | Same collection, product-name, spatial, and date filters |

Catalogue endpoint: `https://catalogue.dataspace.copernicus.eu/odata/v1/Products`  
Returned catalogue records were deduplicated by platform, sensing time, relative orbit, and MGRS tile to distinguish tile-granules from unique acquisition/orbit scenes.

## Historical Sentinel-2 findings

| Measure | Bastar | Eastern Arunachal |
|---|---:|---:|
| Raw matching catalogue records | 450 | 1,101 |
| Deduplicated product tile-granules | 438 | 1,095 |
| Unique acquisition/orbit groups across tiles | 73 | 146 |
| Date span of returned groups | 2021-01-05 to 2021-12-31 | 2021-01-01 to 2021-12-29 |
| MGRS tiles with intersecting products | `44QNG`, `44QNH`, `44QPG`, `44QPH`, `44QQG`, `44QQH` | `46RCQ`, `46RCR`, `46RCS`, `46RDQ`, `46RDR`, `46RDS`, `46REQ`, `46RER`, `46RES` |
| Processing baseline in the deduplicated records | `0500` | `0500` |
| Product tile-cloud metadata present | 438 / 438 | 1,095 / 1,095 |
| Tile-cloud metadata: median / mean | 45.90% / 46.55% | 62.78% / 56.58% |
| Tile-granules with `cloudCover <= 20%` | 176 / 438 (40.2%) | 276 / 1,095 (25.2%) |
| Unique groups with at least one intersecting tile at `<=20%` | 36 / 73 (49.3%) | 72 / 146 (49.3%) |
| Unique groups with at least one intersecting tile at `<=40%` | 41 / 73 (56.2%) | 90 / 146 (61.6%) |

The `<=20%` and `<=40%` figures are descriptive filters, not measured AOI clear-pixel fractions. The product-level `cloudCover` attribute is tile-level metadata. Sentinel Hub documentation explicitly cautions that a tile estimate can differ from local cloudiness inside the requested AOI. A group with one lower-cloud tile does not establish that the full AOI, or all tiles needed to cover it, is clear.

The unique group counts are not counts of independent full-AOI observations: one sensing/orbit group can comprise multiple MGRS tile products. They are reported separately from the tile-granule counts to avoid treating every product record as a distinct scene.

## Required bands and matching quality layers

The official Sentinel Hub Sentinel-2 L2A band table lists B02 (blue), B03 (green), B04 (red), and B08 (NIR) at 10 m. Thus these bands are supported by the L2A data type and are listed as standard L2A bands in the catalogue summary. The SAFE payloads were not downloaded or inspected, so per-product band-file integrity is **not independently verified**.

Official Sentinel Hub documentation also lists:

- SCL, Sen2Cor scene classification: 20 m.
- CLD, Sen2Cor cloud probability: 20 m.
- CLP and CLM, s2cloudless cloud probability/mask: 160 m.

These are documented provider capabilities, not a per-scene availability test for every catalogue record above. No Statistical API request was completed, so matching pixel-level QA, AOI cloud/shadow percentages, and QA coverage for the exact selected acquisition groups remain **UNVERIFIED**. For later preparation, categorical SCL/mask data must be aligned with nearest-neighbor resampling; any probability threshold and treatment of cloud shadows must be documented. Cloud masks from another acquisition must not be substituted.

## WorldCover 2021 v200 compatibility

The candidate windows fall inside the following WorldCover map COG objects, confirmed by successful public-object metadata checks and raster-window reads:

- Bastar: `ESA_WorldCover_10m_2021_v200_N18E081_Map.tif`, tile bounds `(81, 18, 84, 21)`.
- Eastern Arunachal: `ESA_WorldCover_10m_2021_v200_N27E090_Map.tif`, tile bounds `(90, 27, 93, 30)`.

The filename tile codes above identify WorldCover map tiles; they are not Sentinel MGRS identifiers. Each AOI window was read at the map's EPSG:4326 grid, `0.0000833333°` pixel spacing, producing 12,000 × 12,000 pixels per one-degree AOI. Counts below are measured from all pixels in those windows, not inferred from catalogue coverage. No zero/nodata pixels occurred in either requested window.

| WorldCover class | Bastar pixels | Bastar share | Eastern Arunachal pixels | Eastern Arunachal share |
|---|---:|---:|---:|---:|
| 10 — tree cover | 41,962,827 | 29.1409% | 99,638,309 | 69.1933% |
| All other valid classes | 102,037,173 | 70.8591% | 44,361,691 | 30.8067% |
| Total | 144,000,000 | 100% | 144,000,000 | 100% |

Both candidates therefore have WorldCover class-10 and non-tree labels. Bastar has substantially more non-tree/land-cover diversity in the AOI window; Eastern Arunachal is strongly tree-cover dominated. The existing spatial-split dataset has approximately 68.0% tree pixels in training and 67.7% in validation, so Eastern Arunachal has a similar overall class proportion, while Bastar would provide a stronger class-composition shift.

WorldCover is a reference land-cover product, not field-verified ground truth. Matching its grid to future Sentinel imagery still requires explicit CRS, transform, pixel-origin, and resampling checks. Use nearest-neighbor resampling for the categorical label.

The existing cloud-mask requirement is recorded in `D:\Deforestation\backend\ai_training\unet_forest\training_config.json` (`cloud_mask.required_source`); the preparation report records that the current image-validity mask excludes nodata but not clouds (`preparation_report.json`, lines 159–160).

## Geographic independence and patch potential

The existing source raster is `D:\Deforestation\backend\ai_training\source_data\sentinel2_rgbnir_2021_N11E076.tif`, covering approximately `76–77°E, 11–12°N`. The existing validation quadrant is `76.5–77°E, 11–11.5°N`; its 256-pixel exclusion buffer is recorded in `dataset_v2_spatial_buffer_256px\split_report.json`.

Neither candidate box overlaps the source/training footprint or validation/buffer footprint. Approximate center-to-center distances from the source tile center `(76.5, 11.5)` are 1,097 km to Bastar and 2,439 km to Eastern Arunachal. These are geographically independent candidates; they do not establish that a future selected image has complete coverage.

At the project grid spacing and 256-pixel patch size, a fully covered 12,000 × 12,000 window has an upper bound of `floor(12000/256)^2 = 2,116` non-overlapping patch slots. This is only a geometric upper bound. The number of patches passing the existing 90% valid-pixel requirement is **UNVERIFIED** until an exact image footprint, nodata mask, and per-pixel cloud/shadow mask are assessed.

## Existing integration and acquisition suitability

The current implementation is in `D:\Deforestation\backend\app\services\satellite_service.py`:

- `search_imagery()` defaults to a rolling `days_back=30` interval and filters by tile `cloudCover`; it does not offer a fixed historical range.
- `acquire_aoi_temporal_image()` requests B04/B03/B02/B08 for a date, but the time range spans the whole UTC day and does not pin the catalogue product ID or MGRS tile.
- The temporal request uses a 5 km bbox and 167 × 167 output, approximately 30 m per pixel, rather than a verified 10 m grid aligned to WorldCover.
- It does not request SCL, CLD, CLP, or CLM, and does not write a provenance record containing the selected exact source product identifiers.
- It writes image outputs; it was not invoked for this assessment.

The integration therefore demonstrates four-band/date-filter request capability but is **not sufficient unchanged** to produce a reproducible 10 m independent test dataset with exact-scene QA, alignment, and provenance.

Relevant implementation references: `D:\Deforestation\backend\app\services\satellite_service.py`, `search_imagery()` lines 99–110; date-bounded RGB request lines 165–188; `acquire_aoi_temporal_image()` lines 232–275. Configured Copernicus endpoints are in `D:\Deforestation\backend\app\config\settings.py`, lines 59–61. The source raster and corrected spatial split are documented in `D:\Deforestation\backend\ai_training\unet_forest\preparation_report.json` and `D:\Deforestation\backend\ai_training\unet_forest\dataset_v2_spatial_buffer_256px\split_report.json`.

## Comparison and recommendation

**Provisional priority: Bastar.** This is not a selection based on catalogue count. Bastar has lower tile-cloud median and mean metadata, a larger share of tile-granules under the descriptive 20% threshold, and a more varied tree/non-tree label mix that tests a different class composition from the existing training split. Both candidates are spatially independent. Eastern Arunachal remains a viable alternative and has twice as many unique acquisition/orbit groups, but its tile-cloud metadata is higher and its class-10 share closely matches the current dataset.

This recommendation is conditional. The proportion of unique groups having at least one tile at `<=20%` is the same in both areas (49.3%), and tile-cloud metadata does not establish local clear pixels. Before selecting a specific observation, a metadata/statistics-only request must verify exact scene coverage and per-pixel SCL/CLD/CLP quality over the full Bastar AOI. If those checks show insufficient clear coverage or missing QA, compare Eastern Arunachal using the same method. Do not download or prepare the independent dataset on the basis of tile-cloud percentages alone.

**Acquisition status:** The assessment can proceed to a small, read-only Statistical API/quality-layer verification for Bastar. It cannot yet proceed to imagery acquisition or patch preparation with verified clear-pixel yield.

## Sources

- Copernicus Data Space OData documentation: https://documentation.dataspace.copernicus.eu/APIs/OData.html
- Sentinel-2 L2A bands, data type, resolutions, and tile cloud-cover caveat: https://docs.sentinel-hub.com/api/latest/data/sentinel-2-l2a/
- Sentinel Hub cloud masks and CLP/CLM behavior: https://docs.sentinel-hub.com/api/latest/user-guides/cloud-masks/
- Sentinel Hub Statistical API (statistics without image downloads): https://docs.sentinel-hub.com/api/latest/api/statistical/
- ESA WorldCover data access and license: https://esa-worldcover.org/en/data-access
- Existing OAuth status record: `D:\Deforestation\backend\ai_training\unet_forest\review_reports\auth_check_2026-12-03_153728\authentication_report.md`
- Existing preparation details: `D:\Deforestation\backend\ai_training\unet_forest\preparation_report.json`
- Existing spatial split: `D:\Deforestation\backend\ai_training\unet_forest\dataset_v2_spatial_buffer_256px\split_report.json`
- Detailed per-product metadata: `D:\Deforestation\backend\ai_training\unet_forest\review_reports\historical_test_assessment_2026-12-03_154437\scene_metadata_summary.csv`
