# Sentinel-2 Cloud-Quality and Independent Test Data Acquisition Report

**Review date:** 2026-12-03  
**Project:** `D:\Deforestation`  
**U-Net workspace:** `D:\Deforestation\backend\ai_training\unet_forest`  
**Status:** Acquisition stopped before download because authenticated access is required and was not available.

## Executive summary

The existing dataset/configuration and storage were inspected before acquisition. Read-only Copernicus Data Space catalogue queries confirmed 2021 Sentinel-2 L2A product coverage in both proposed candidate windows. The proposed `N19E082` and `N27E092` are geographic one-degree naming labels, not MGRS identifiers; actual MGRS identifiers were parsed from returned product names.

No scene imagery, SCL, cloud-probability, Cloud Score+, WorldCover test labels, or test patches were downloaded. Cloud-match coverage, class balance, and clear-pixel yield could not be verified. Copernicus Data Space documentation requires an access token for product downloads; Earth Engine scene-level collection matching requires an authorized Earth Engine account/project. No authorized provider credentials/session were supplied. No attempt was made to access credentials, `.env`, or credential stores. Under the approval constraints, acquisition stopped here.

**No independent area is selected yet.** Both candidates have evidence of Sentinel-2 L2A coverage, but neither satisfies all required suitability checks.

## Phase 1: Existing project and storage inspection

Inspected:

- `backend\ai_training\unet_forest\preparation_report.json`
- `backend\ai_training\unet_forest\normalization.json`
- `backend\ai_training\unet_forest\training_config.json`
- `backend\ai_training\unet_forest\dataset_v2_spatial_buffer_256px\split_report.json`
- `backend\ai_training\unet_forest\review_reports\pretraining_readiness_2026-12-03_140443\readiness_report.md`
- `backend\ai_training\unet_forest\review_reports\split_correction_2026-12-03_141357\final_readiness_report.md`
- `backend\ai_training\unet_forest\review_reports\external_test_readiness_2026-12-03_143154\final_readiness.md`

### Existing image grid and data contract

The actual 2021 source raster was opened read-only:

- Path: `backend\ai_training\source_data\sentinel2_rgbnir_2021_N11E076.tif`
- Dimensions: 12,000 x 12,000 pixels; 4 bands; `uint16`
- Band order: B04 red, B03 green, B02 blue, B08 NIR
- CRS: EPSG:4326
- Pixel spacing: 0.0000833333333 degrees in both axes; nominal source product resolution 10 m
- Transform: `(8.333333333333333e-05, 0, 76, 0, -8.333333333333333e-05, 12, 0, 0, 1)`
- Nodata: 0 in all bands; scales: 0.0001
- Product: annual median Sentinel-2 L2A RGBNIR, `N11E076`, V2.0.0, year 2021
- Existing target: ESA WorldCover 2021 class 10
- Existing v2 spatial split: 1,540 train patches, 484 validation patches, 92 buffer-excluded patches; validation remains within the same source tile.

Frozen normalization from `normalization.json` (unchanged):

- Reflectance scale: 0.0001
- RGB means: `[0.485, 0.456, 0.406]`
- RGB standard deviations: `[0.229, 0.224, 0.225]`
- NIR mean: `0.27475208745992935`
- NIR standard deviation: `0.046997919360242356`
- NIR statistics were computed from valid training pixels only. No test-data statistics were calculated.

The current training config marks cloud QA unavailable and validity as nodata-only. Existing source data contains five files (two Sentinel composites, two WorldCover rasters and one Hansen loss-year raster); none is an independent test source or cloud QA layer.

### Storage inspection

- D: free space: **223,389,810,688 bytes** (approximately **208 GiB**) at inspection time.
- Existing source-data files: 5; total **1,588,959,671 bytes**.
- Existing `dataset/`: 67 files; **413,886,644 bytes**.
- Existing `dataset_v2_spatial_buffer_256px/`: 66 files; **395,835,459 bytes**.

These are inspection-time values and may change. No existing dataset or source file was modified.

## Public catalogue coverage investigation

Read-only queries were made against the official Copernicus Data Space OData catalogue for Sentinel-2 products whose names contain `MSIL2A_2021`, acquisition dates in 2021, and footprints intersecting each proposed one-degree WGS84 polygon. The queries did not request or download product assets. Counts below are catalogue product records, not deduplicated unique acquisitions; a complete scene manifest must remove any reprocessed product duplicates before dataset creation.

| Candidate polygon | Catalogue result | Actual MGRS identifiers observed in product names | Acquisition-date evidence |
|---|---:|---|---|
| Bastar candidate, 82-83 E / 19-20 N (`N19E082` geographic label) | 450 matching products; all 450 returned | `44QNG`, `44QNH`, `44QPG`, `44QPH`, `44QQG`, `44QQH` | Returned results span 2021-01-05 through 2021-12-31 |
| Eastern Arunachal candidate, 92-93 E / 27-28 N (`N27E092` geographic label) | 1,101 catalogue matches; query returned the first 1,000 due to the configured response cap | `46RCQ`, `46RCR`, `46RCS`, `46RDQ`, `46RDR`, `46RDS`, `46REQ`, `46RER`, `46RES` observed in returned records | Returned 1,000-record sample spans 2021-01-01 through 2021-12-29; this is not a complete per-tile date audit |

This confirms catalogue-level L2A product coverage only. It does **not** prove that every product payload is currently downloadable, that a cloud-quality asset exists for each scene, or that the candidate has sufficient cloud-free data or label balance. The Arunachal result was capped and would need full pagination for a complete product manifest.

## Phase 2: Cloud-quality data and masking

### Availability and blocker

- No local cloud-quality layer or contributing-scene manifest exists for the current 2021 annual composite.
- The annual composite cannot be assigned a mask from an unrelated scene/date. Its original constituent observations and mask aggregation recipe are not present locally.
- Sentinel-2 L2A products can supply scene-specific SCL, but the product payloads and exact SCL-to-scene correspondences were not downloaded or checked.
- `COPERNICUS/S2_CLOUD_PROBABILITY` and optional `GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED` could not be joined to actual candidate scene IDs without authorized Earth Engine access.
- Copernicus Data Space's official [token documentation](https://documentation.dataspace.copernicus.eu/APIs/Token.html) states that an access token is required to download catalogue products. No authorized token was provided.
- No probability threshold was selected or applied. A threshold without the actual QA data and local review would be invented.

### Mask method if access is granted

For any future test composite, use only scene-matched QA and preserve acquisition dates, product/granule identifiers, QA identifiers, processing versions, and coverage:

1. Prefer the corresponding L2A SCL per observation, or join s2cloudless/Cloud Score+ to the exact source observation ID.
2. Exclude cloud, cirrus, shadow, defective/no-data and any approved snow classes per observation before compositing. Keep nodata and cloud validity separately recorded.
3. If using cloud probability, select and document a threshold after examining actual candidate QA; do not adopt an unverified threshold here.
4. Composite valid observations and record cloud-masked and valid-observation coverage. A QA mismatch or missing QA must not be interpreted as clear.

This would be a newly prepared test composite, not a cloud mask for the existing annual training composite. Do not claim cloud-consistent training/test processing unless the current training composite's provenance or an aligned official quality mask is obtained.

## Phase 3: Candidate assessment

Both proposed geographic windows are far outside the existing N11E076 training/validation tile and its split buffer. The candidate bounding boxes therefore show no geographic overlap with the current source bounds.

| Requirement | Bastar | Eastern Arunachal |
|---|---|---|
| 2021 Sentinel-2 L2A catalogue coverage | PASS at catalogue level | PASS at catalogue level; result pagination incomplete |
| Actual MGRS IDs verified from names | PASS; six observed | PASS; nine observed in returned records |
| Scene-matched cloud QA coverage | NOT VERIFIED | NOT VERIFIED |
| WorldCover 2021 v200 candidate coverage/readability | NOT VERIFIED locally | NOT VERIFIED locally |
| Tree/non-tree pixel counts or balance | NOT VERIFIED | NOT VERIFIED |
| Clear-pixel yield after QA | NOT VERIFIED | NOT VERIFIED |
| Geographically separate from existing source tile | PASS by candidate coordinate bounds | PASS by candidate coordinate bounds |
| Selection decision | **Not selected** | **Not selected** |

No area is silently substituted. Selection requires checking cloud-QA coverage, exact WorldCover pixels/class counts, usable clear-pixel yield, and a complete source manifest for the selected test window.

## Phase 4: Dataset preparation outcome

No independent dataset directory was created. Therefore there are no prepared images, masks, patches, transforms, checksums, source manifests, or acquired licenses/attributions to report. Test normalization was not recomputed; the plan is to load the existing training `normalization.json` unchanged after data access is approved.

No cloud mask was attached to the existing annual composite, and no 2020 imagery was mixed with 2021 labels.

## Phase 5: QA results

| QA item | Result |
|---|---|
| Existing source raster opens and metadata is readable | PASS |
| Existing four-band order, grid, CRS, scale and nodata inspected | PASS |
| Existing split report and normalization source inspected | PASS |
| Sentinel-2 2021 catalogue coverage | PASS at metadata-query level for both candidate windows |
| Exact cloud-mask correspondence and scene-level QA coverage | NOT VERIFIED |
| Downloaded file integrity/readability | NOT APPLICABLE - no downloads |
| Candidate WorldCover pixel alignment and class distribution | NOT VERIFIED |
| Candidate clear-pixel percentage | NOT VERIFIED |
| Test patch duplicates / pixel-level train-validation separation | NOT APPLICABLE - no test patches created |
| Test normalization source | NOT APPLICABLE - no test data prepared; frozen training settings recorded above |
| Existing source/dataset preservation | PASS - no existing data was written |

No automated dataset tests, raster reprojection, mask generation, model operation, inference, forward pass, GPU benchmark, training, or package installation was performed.

## Data source, attribution, and access

- Sentinel-2 catalogue discovery: [Copernicus Data Space OData API](https://documentation.dataspace.copernicus.eu/APIs/OData.html). The catalogue query was metadata-only. Product download requires an authorized CDSE token. Attribute Sentinel-2/Copernicus and retain product IDs and processing details if subsequently acquired.
- Potential cloud-probability source: [Earth Engine Sentinel-2 Cloud Probability catalog](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_CLOUD_PROBABILITY). Exact candidate scene joins were not queried. Earth Engine account/project authorization is needed for use.
- Optional cloud-quality source: [Earth Engine Cloud Score+ catalog](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_CLOUD_SCORE_PLUS_V1_S2_HARMONIZED). Per-scene availability was not verified.
- Labels: [ESA WorldCover 2021 v200 catalog](https://developers.google.com/earth-engine/datasets/catalog/ESA_WorldCover_v200), class 10 = tree cover. Candidate pixels were not fetched or counted. Follow the source license/attribution, including CC BY 4.0 where applicable.

## Exact downloaded files

**None.** No external files were downloaded. No new dataset, source raster, cloud mask, label raster, package, or checkpoint was created.

## Preservation and safety

Only this new report folder was created:

`D:\Deforestation\backend\ai_training\unet_forest\review_reports\acquisition_readiness_2026-12-03_150507\`

Existing source data, both prepared datasets, prior reports, YOLO artifacts, FastAPI, and frontend were left untouched. No credentials or `.env` contents were read. No access attempt using credentials, paid service, or quota-consuming export was made. **U-Net training was not started.**

## Remaining blockers and next action

1. Provide or authorize a CDSE access method for product downloads, or an authorized Earth Engine account/project for imagery, cloud QA, and WorldCover access. Do not place credentials in source files or reports.
2. After access is available, paginate and retain complete 2021 scene manifests for each candidate; inspect actual QA matches and WorldCover coverage/class distribution.
3. Select an area only after cloud-valid yield and tree/non-tree counts meet agreed criteria. If both candidates fail, evaluate alternatives explicitly before substituting.
4. Prepare a new versioned test dataset, reuse the existing normalization file unchanged, and run raster/patch QA. Keep it separate from train and validation.
5. Continue to defer all training, inference, forward passes, and GPU benchmarks until separately approved.

## Final readiness verdict

**BLOCKED**

Sentinel-2 scene coverage is verified only at the public catalogue metadata level. Authenticated downloads and the data needed to verify matching QA, WorldCover class balance, and clear-pixel yield are unavailable in this run. No acquisition or dataset-preparation success is claimed.
