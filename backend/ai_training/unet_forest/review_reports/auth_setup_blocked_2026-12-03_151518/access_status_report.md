# Authorized Satellite Access and Dataset Preparation Status

**Review date:** 2026-12-03  
**Project:** `D:\Deforestation`  
**Status:** BLOCKED - local authentication was reported successful, but no authenticated access session is available to this acquisition run.

## 1. Authentication inspection

### Existing Copernicus integration

Inspected:

- `D:\Deforestation\backend\app\config\settings.py`
- `D:\Deforestation\backend\app\services\satellite_service.py`
- Existing acquisition/readiness reports in `D:\Deforestation\backend\ai_training\unet_forest\review_reports\`

The backend settings define:

- `COPERNICUS_CLIENT_ID`: **PRESENT** in `backend\.env`
- `COPERNICUS_CLIENT_SECRET`: **PRESENT** in `backend\.env`
- Process-environment overrides for both: **MISSING**
- Effective `DEMO_MODE`: **FALSE**
- Effective `USE_MOCK_SATELLITE`: **FALSE**

Credential values were not read into output, copied, reported, or sent by this task. The settings file loads `.env` relative to the process working directory, so the backend must be started with `D:\Deforestation\backend` as its working directory (or with approved process-environment configuration).

The service requests a token from the CDSE identity endpoint using OAuth2 `client_credentials`. This matches the official [Sentinel Hub OAuth authentication guide](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Overview/Authentication.html), which requires an active OAuth client created through the CDSE dashboard. The OData guide's `cdse-public` username/password example is a different flow; do not replace the existing client configuration with it without an explicit decision.

The local OAuth result was represented by the user as `1` after being offered the “Authenticated” first choice. It is recorded here as **user-reported authentication success**, not an independently verified token exchange. This task did not make an authenticated request or receive/store a token.

### Google Earth Engine

- Python Earth Engine API in the backend venv: **MISSING**
- `earthengine` CLI: **MISSING**
- Local Earth Engine credentials file: **MISSING**

No Earth Engine authentication was performed. Using that provider would require an approved package installation, browser authentication, and a Cloud project authorized for Earth Engine, as described in the [official authentication guide](https://developers.google.com/earth-engine/guides/auth).

## 2. Existing service suitability

The existing service is not a suitable acquisition pipeline for this independent 2021 test dataset:

- `search_imagery()` searches a recent `days_back` window (default 30 days), not a 2021 annual period.
- It filters using scene-level scalar cloud-cover metadata; it does not fetch or apply pixel-level SCL/cloud-probability/shadow masks.
- `acquire_aoi_temporal_image()` requests a day-specific 5 km clip and writes under the application satellite-data directory, outside the isolated U-Net workspace.
- The service does not prepare WorldCover labels, a separate valid-pixel mask, provenance manifests, or 256 x 256 independent test patches.

No FastAPI service, route, setting, or credential was changed or invoked.

## 3. Candidate-area catalogue evidence

Earlier unauthenticated, metadata-only Copernicus OData queries confirmed 2021 Sentinel-2 L2A catalogue records intersecting the two proposed geographic windows. `N19E082` and `N27E092` are geographic window labels, not MGRS IDs.

- **Bastar window (82-83 E, 19-20 N):** 450 product records returned; MGRS identifiers observed in product names: `44QNG`, `44QNH`, `44QPG`, `44QPH`, `44QQG`, `44QQH`.
- **Eastern Arunachal window (92-93 E, 27-28 N):** 1,101 catalogue matches; first 1,000 returned; MGRS identifiers observed: `46RCQ`, `46RCR`, `46RCS`, `46RDQ`, `46RDR`, `46RDS`, `46REQ`, `46RER`, `46RES`.

These are product-record counts, not deduplicated unique acquisitions. The results do not prove cloud-QA availability, WorldCover class balance, or clear-pixel yield. Neither region is selected.

## 4. Data acquisition and preparation

- **Provider:** Copernicus Data Space/Sentinel Hub is the preferred route, using the existing OAuth-client configuration.
- **Authentication:** user-reported local success; no token or authenticated session available to this run.
- **Downloaded files:** none.
- **New test dataset:** none.
- **Cloud mask:** none acquired or applied; no cloud-probability threshold selected.
- **WorldCover 2021 v200 labels:** no candidate tiles acquired or pixel counts computed.
- **Normalization:** existing `normalization.json` remains untouched; no test-derived statistics were computed.
- **Training / inference / forward pass / GPU benchmark:** not run.

Because no data were downloaded, file integrity, raster alignment, cloud-mask correspondence, class distribution, clear-pixel percentage, duplicate patches, and test-dataset spatial QA are **NOT VERIFIED / NOT APPLICABLE**.

## 5. Storage and preservation

At the prior inspection, D: had approximately 208 GiB free. Existing datasets and source data were not modified. This task created only this report:

`D:\Deforestation\backend\ai_training\unet_forest\review_reports\auth_setup_blocked_2026-12-03_151518\access_status_report.md`

No package was installed. No `.env` values were displayed or copied into this report. YOLO artifacts, FastAPI, and frontend files were not changed.

## 6. Next step

The local authentication result is not available to the isolated acquisition run. Do not send a password, client secret, access token, refresh token, or API key in chat. To continue without exposing credentials, run an approved local acquisition workflow on the user's machine that reads the existing backend `.env`, authenticates directly with CDSE, and writes only to a new versioned U-Net workspace folder; then the resulting imagery, QA, and labels can be subjected to the documented preparation and QA checks. Do not overwrite or modify existing configuration.

## Final verdict

**BLOCKED**

Authentication is only user-reported. No authenticated catalogue/download request, external file, test dataset, or QA result is claimed.
