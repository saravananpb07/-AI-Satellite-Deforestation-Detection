# Data Access and Limitations

**Assessment date:** 2026-12-03  
**Status:** Metadata and label assessment completed; exact pixel-quality/acquisition readiness remains unverified.

## Access performed

- Copernicus Data Space OData catalogue: read-only metadata search using collection `SENTINEL-2`, product-name filter `MSIL2A_2021`, candidate AOI spatial intersection, and the explicit interval `[2021-01-01, 2022-01-01)`.
- Product `cloudCover` attributes were expanded from catalogue records. All deduplicated rows in `scene_metadata_summary.csv` contain a tile-level value.
- ESA WorldCover 2021 v200: public COG object metadata checks and remote range reads of only the two one-degree candidate windows. No complete map raster was saved locally.
- Existing authentication report states OAuth returned HTTP 200 with a 1,800-second expiry. This assessment did not print, save, or disclose credentials or tokens.

## Not accessed or not verified

1. **No Sentinel-2 imagery was downloaded.** Catalogue intersection records and listed MGRS tiles do not prove that the union of product footprints fully covers the entire 1° × 1° AOI at one acquisition.
2. **No pixel-level cloud/shadow statistics were obtained.** OData `cloudCover` is product/tile-level metadata. It is not a substitute for AOI-level clear-pixel fraction.
3. **No exact per-scene SCL/CLD/CLP/CLM availability test was performed.** Official Sentinel Hub documentation lists these layers and their resolutions, but exact matching QA for the candidate observations is unverified.
4. **No independent valid-patch count can be claimed.** The 2,116 figure per AOI is only the geometric upper bound for a fully covered 12,000 × 12,000 grid with 256-pixel non-overlapping patches. Actual image coverage, clouds, shadows, nodata, and the existing 90% valid-pixel threshold are not evaluated.
5. **Per-product B04/B03/B02/B08 file presence was not checked inside SAFE archives.** The L2A data type supports all four bands at 10 m; the actual product payloads were not downloaded.
6. **WorldCover label alignment to any future Sentinel export is not yet proven.** Both support a 10 m-scale EPSG:4326 grid, but the output grid origin, CRS transform, and resampling must be checked explicitly.
7. **No image dates were selected for compositing.** If multiple dates are combined later, the compositing rule and retained source identifiers must be recorded. A per-pixel QA mask must correspond to the same observation(s) as the reflectance.
8. **Current Process API implementation needs follow-up before acquisition.** The existing temporal request spans a full UTC day, does not pin the selected OData product ID, requests 167 × 167 pixels over an approximately 5 km bbox (about 30 m output spacing), does not request QA layers, and does not persist complete source provenance.
9. **Statistical API account/permission behavior, quotas, and exact endpoint access were not tested.** Official documentation describes statistics without image downloads; perform that read-only check before any imagery request.

## Recommended next action

Use the already configured Copernicus/Sentinel Hub access for a small, read-only Statistical API request over the Bastar AOI and a carefully bounded 2021 time interval. Request data/QA statistics for the same selected acquisition windows, including SCL or CLD and data-mask validity. Confirm (a) acquisition time and source/coverage, (b) full AOI coverage, (c) clear and shadow-masked pixel percentage, and (d) WorldCover class mix after the valid-data mask. If the check is insufficient or unavailable, assess Eastern Arunachal with identical criteria. Do not download imagery or prepare patches until those results support a specific selection.

## Preservation, disk, and licensing

- Existing Sentinel/WorldCover training data, `normalization.json`, model files, YOLO artifacts, backend, frontend, and configuration were not modified.
- No packages were installed; no model training, inference, forward pass, or GPU benchmark was performed.
- Available D: free space at inspection: approximately 223,389,319,168 bytes (208 GiB). No satellite product or complete WorldCover raster was stored.
- Copernicus Sentinel data is subject to the Copernicus Sentinel data legal notice and attribution requirements.
- ESA WorldCover 2021 v200 is provided under CC BY 4.0; retain the required attribution if the data is used downstream.

## References

- Copernicus Data Space OData: https://documentation.dataspace.copernicus.eu/APIs/OData.html
- Sentinel-2 L2A bands/resolutions and tile-cloud caveat: https://docs.sentinel-hub.com/api/latest/data/sentinel-2-l2a/
- Sentinel Hub cloud masks: https://docs.sentinel-hub.com/api/latest/user-guides/cloud-masks/
- Sentinel Hub Statistical API: https://docs.sentinel-hub.com/api/latest/api/statistical/
- ESA WorldCover access and license: https://esa-worldcover.org/en/data-access
