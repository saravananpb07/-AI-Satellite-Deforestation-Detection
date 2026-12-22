# Data Access and Limitations

**Assessment date:** 2026-12-03  
**Project:** `D:\Deforestation`  
**Assessment type:** Read-only provider discovery and aggregate AOI quality assessment.

## Data access summary

| Item | Result |
|---|---|
| Copernicus authentication | **VERIFIED** — official CDSE OAuth token endpoint returned HTTP 200; reported token expiry 1,800 seconds. Credentials and token values were not printed, saved, or included in this report. |
| Catalogue access | **VERIFIED** — official CDSE OData product metadata was queried for Sentinel-2 L2A with explicit 2021 bounds. |
| Statistical quality access | **VERIFIED** — official Sentinel Hub Statistical API returned HTTP 200 for one selected observation per AOI. Only aggregate QA statistics were requested; no imagery payload was downloaded. |
| Bastar selected-scene AOI quality | **VERIFIED at 100 m output spacing** — 98.132969% combined-clear samples. |
| Eastern Arunachal selected-scene AOI quality | **VERIFIED at 100 m output spacing** — 80.327243% combined-clear samples. |
| Best candidate among tested observations | **Bastar** — higher measured combined-clear proportion and complete OData footprint coverage. This is not a full-year pixel-quality ranking. |
| Ready for reproducible image acquisition | **BLOCKED / NOT READY** — exact OData product IDs were not pinned by the Statistics API call, the existing Process API request does not select exact product IDs, and per-product band payload integrity has not been checked. |

## Provider and methods

- **Authentication endpoint:** `https://identity.dataspace.copernicus.eu/auth/realms/CDSE/protocol/openid-connect/token`
- **Catalogue endpoint:** `https://catalogue.dataspace.copernicus.eu/odata/v1/Products`
- **Quality-statistics endpoint:** `https://sh.dataspace.copernicus.eu/statistics/v1`
- **Product family:** Sentinel-2 Level-2A (`sentinel-2-l2a` in the Statistical API)
- **Search period:** 2021-01-01 00:00 UTC inclusive to 2022-01-01 00:00 UTC exclusive
- **AOIs (EPSG:4326, west/south/east/north):** Bastar `(82, 19, 83, 20)`; Eastern Arunachal `(92, 27, 93, 28)`
- **Selected groups:** Bastar `S2B_20210224T045759_R119`; Eastern Arunachal `S2A_20210101T043151_R133`
- **Quality layers:** SCL, CLP, CLM, and `dataMask`; CLD was not used and its per-observation availability is **UNVERIFIED**.
- **Statistics resolution:** 100 m in local UTM, nearest-neighbor resampling. SCL is natively 20 m; CLP and CLM are natively 160 m. The resulting percentages are not native-resolution cloud percentages.
- **Clear definition:** data-valid samples with SCL 4/5/6, CLM=0, and CLP<102/255 (approximately 40%). SCL class 2 (dark/topographic shadow in the 2021 classification) is excluded.

The one-second time filters for the two Statistics API calls match the corresponding catalogue acquisition start timestamps; each call was aggregated over that UTC day. The Statistics API response does not return the source product identifiers. Therefore, the time-window-to-acquisition match is **VERIFIED**, but exact product-version association is **UNVERIFIED**.

## Evidence and distinctions

### Verified

- OAuth succeeded without exposing credentials or tokens.
- The source catalogue contains 73 Bastar acquisition/orbit groups and 146 Eastern Arunachal groups across 2021.
- The selected Bastar acquisition has six selected products and the selected Eastern Arunachal acquisition has nine; exact IDs, SAFE names, tile IDs, and metadata are in `selected_scene_manifest.csv`.
- OData product-footprint unions for those selected groups cover 100.0% of each AOI. This verifies footprint geometry only.
- The selected observations returned 100 m aggregate QA statistics with valid `dataMask` samples for all AOI geometry samples at that output grid.
- Required L2A band names B04, B03, B02, and B08 are supported by the provider product specification at 10 m.
- The source-CSV recount gives 20 complete-tile Bastar groups and 5 complete-tile Eastern Arunachal groups for which every tile's metadata cloud cover is at most 20%. The Eastern Arunachal recount differs from an earlier narrative value of 7; the source CSV was used for this report.

### Estimates or previously reported figures

- WorldCover 2021 v200 class-10 coverage is 29.14% for Bastar and 69.19% for Eastern Arunachal, based on the prior candidate-region assessment. Those raster proportions were not recalculated during this phase.
- 100 m statistics give a broad AOI-level indication of usable clear coverage for the selected date, but do not estimate 10 m pixel-level coverage or valid 256 × 256 patch counts.

### Unverified

- Whether the Statistics API internally used precisely the listed OData product versions rather than another matching acquisition-time record.
- SAFE payload integrity and actual presence/decodability of B04, B03, B02, and B08 for every listed product.
- Native 10 m cloud/shadow proportions, quality-layer resampling effects below 100 m, and annual all-date clear-pixel frequency.
- Spatial arrangement of clear/invalid pixels, resulting patch uniqueness, and count of patches meeting the existing 90% valid-pixel requirement.
- A complete WorldCover raster alignment and class histogram for the candidate AOIs using the intended target grid.
- Account billing status; no billing or quota details were queried.
- CLD availability for the exact selected observations.

### Blocked for now

- **Reproducible image acquisition:** the existing `satellite_service.py` Process API path queries a whole date range and requests a fixed 167 × 167 raster for the four bands. It does not pin OData product IDs, nor has an exact 10 m aligned export been validated. The selected OData products' footprint coverage does not substitute for checking downloaded payloads.
- **Final independent-test readiness:** no image/WorldCover files were acquired and aligned, so per-pixel label validity, class distribution after masking, patch yield, and grid alignment remain untested.

## Preservation and scope

- No satellite imagery or complete WorldCover raster was downloaded.
- No U-Net dataset, patch, normalization, model, or training configuration was modified.
- No YOLO, FastAPI, or frontend files were modified.
- No packages were installed.
- No training, inference, forward pass, or GPU benchmark was performed.
- Only the requested assessment reports and CSV/JSON evidence files were written to this timestamped report folder.

## Recommended next step

Keep Bastar as the preferred independent test-area candidate. Before any acquisition, verify a supported route that binds the request to the exact selected product IDs and produces a reproducible 10 m grid with B04/B03/B02/B08 and matching QA. Then, only after acquisition is authorized, validate payload integrity, co-registration, WorldCover alignment, valid-pixel percentage, and patch-scale yield. Do not recalculate or alter the frozen training-derived `normalization.json`.

## References

- Copernicus OData API: https://documentation.dataspace.copernicus.eu/APIs/OData.html
- Copernicus OAuth token API: https://documentation.dataspace.copernicus.eu/APIs/Token.html
- Sentinel Hub Statistical API: https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Statistical.html
- Sentinel-2 L2A collection: https://docs.sentinel-hub.com/api/latest/data/sentinel-2-l2a/
- Cloud masks and CLP/CLM: https://docs.sentinel-hub.com/api/latest/user-guides/cloud-masks/
- SCL classes: https://custom-scripts.sentinel-hub.com/custom-scripts/sentinel-2/scene-classification/
