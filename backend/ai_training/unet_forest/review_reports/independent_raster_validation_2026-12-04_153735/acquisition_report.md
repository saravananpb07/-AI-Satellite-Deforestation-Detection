# Controlled Sentinel-2 Asset Acquisition Report

Assessment: 2026-12-04  
Result: **BLOCKED BEFORE RASTER ACQUISITION**

## Preflight

- Read all five reports in `review_reports/controlled_raster_validation_plan_2026-12-04_153139`.
- Manifest contains 12 assets and the two requested UUIDs/SAFE product names match the exact products in the plan.
- Required file paths and OData `ContentLength` values match the existing asset manifest and prior metadata-only OData inventory. The current content endpoint did not return asset metadata during the failed transfer probes, so those lengths were not refreshed in this run.
- D: had **208.05 GiB free**, above the planned 6 GiB reserve. The proposed raw-data target did not exist.
- Client-credentials token request to the official CDSE OAuth endpoint returned HTTP 200; token expiry was 1,800 seconds. No credentials, token, or response body were printed, saved, or included in this report.

## Selective endpoint check and stop reason

- Individual asset `HEAD` requests returned HTTP 405 for all 12 files; this method was not accepted by the content endpoint.
- A bounded `GET Range: bytes=0-0` probe was then issued against each of the 12 exact asset-node `$value` paths. All returned HTTP 401. No response body or raster byte was read or written.
- Selective asset retrieval is therefore **not verified**. Resource authorization failed even though token issuance succeeded. Following the stop condition, no full file download, alternate endpoint, alternate credential flow, or full SAFE archive fallback was attempted.

## Acquisition outcome

**0 of 12 assets downloaded; 0 raster bytes saved.** No staging/raw directory was created. Consequently, JP2 decoding, actual byte lengths, raster metadata, pixel statistics, and patch yield could not be evaluated.

Likely next action: the project owner should verify the account/client's authorization for individual product-node content retrieval with Copernicus Data Space and confirm the documented download route/entitlement. Do not paste credentials into chat or change `.env`. Retry only after the access issue is resolved and explicitly authorized.

No datasets, model files, normalization, application code, or configuration were changed. No imagery, labels, or training data were processed.
