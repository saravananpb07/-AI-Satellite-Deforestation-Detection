# Copernicus Authentication and Historical Data Capability Assessment

**Review date:** 2026-12-03  
**Project:** `D:\Deforestation`  
**Status:** BLOCKED - no authenticated provider request was performed; no data was downloaded.

## 1. Authentication status

### Existing configuration

Read-only inspection of `backend\app\config\settings.py` and `backend\app\services\satellite_service.py` found:

- `COPERNICUS_CLIENT_ID`: **PRESENT** in `backend\.env`
- `COPERNICUS_CLIENT_SECRET`: **PRESENT** in `backend\.env`
- Process-environment overrides: **MISSING**
- Effective `DEMO_MODE`: **FALSE**
- Effective `USE_MOCK_SATELLITE`: **FALSE**
- Token endpoint configured in settings: `https://identity.dataspace.copernicus.eu/auth/realms/CDSE/protocol/openid-connect/token`
- Grant used by the existing client: OAuth2 `client_credentials`

Only presence/absence was checked; credential values were not printed, recorded, or sent. The settings file uses `.env` relative to the process working directory, so backend execution must load settings from `D:\Deforestation\backend` unless approved process environment variables are supplied.

The user previously indicated a successful local check by selecting the first offered status. This is recorded as **user-reported success**, not as a verified HTTP exchange. This assessment did not send an authentication request and therefore has no HTTP status category or expiry duration to report. It did not receive, write, or log a token.

The existing service logs `response.text` when its token request fails. It was not invoked for authentication testing.

### Google Earth Engine status

Previously checked in the local backend environment:

- Earth Engine Python API: **MISSING**
- `earthengine` CLI: **MISSING**
- Local Earth Engine credentials file: **MISSING**

No Earth Engine authentication or installation was attempted.

## 2. Existing service capability inspection

| Capability | Provider/API capability | Existing implementation |
|---|---|---|
| Historical L2A imagery | Sentinel-2 L2A archive extends back to 2016, with global availability since 2017, according to Sentinel Hub documentation. | `acquire_aoi_temporal_image()` accepts a date string and constructs a one-day `timeRange`; historical dates are technically expressible. No historical 2021 request was made. |
| Exact acquisition selection | Process API can filter time ranges and mosaic data; product-level OData returns source product identities. | Search uses a recent window (default 30 days), returns one product ID, but the subsequent processing request is only date-filtered and does not pin that product ID/granule. Exact source acquisition is not guaranteed. |
| Required bands | Sentinel Hub L2A has B04, B03, B02 and B08, each at 10 m. | The temporal evalscript requests and outputs these four bands in the required B04, B03, B02, B08 order. |
| Pixel-level quality | Sentinel Hub L2A exposes SCL (20 m), Sen2Cor cloud probability `CLD` (20 m), and s2cloudless `CLP` / `CLM` (160 m). SCL class 3 is cloud shadow. CLM uses 0 = clear, 1 = cloud, 255 = no data; CLP is 0-255 and must be scaled to 0-1. | The current evalscript requests only B04/B03/B02/B08 and `dataMask`. It does not request or apply SCL, CLD, CLP, or CLM, and does not mask shadows. |
| Cloud/shadow masking | Can be implemented in a per-observation evalscript using matching QA bands, subject to API mosaicking semantics. | Not implemented. `maxCloudCoverage` in scene search is a scene/tile-level percentage, not a pixel mask. |
| GeoTIFF export | Process API supports TIFF responses for an AOI and requested CRS. | Code requests `image/tiff` with a bbox/CRS and dimensions, then writes response bytes. It does not reopen the file to verify CRS/transform, dimensions, band metadata, or actual georeferencing. |
| Acquisition provenance | Process API provides temporal/source metadata mechanisms; OData provides product IDs and product metadata. | Search returns a scene name, product ID, date, and scalar cloud cover, but that product ID is not passed into the Process request. No source-scene manifest or sidecar is written with the TIFF. |
| Output location | — | The existing acquisition method writes under the application satellite-data directory, not the isolated U-Net workspace. It is not suitable unchanged for this task. |

The Process API can express historical date ranges and has relevant QA bands, but the existing application implementation does not deliver a reproducible, cloud-screened, scene-attributed annual composite. No FastAPI route or service was changed.

## 3. Provider requests and historical candidate evidence

### Requests made in this assessment

- Official documentation pages were fetched for Sentinel Hub OAuth authentication, Sentinel-2 L2A data, Process API, cloud masks, CDSE quotas, and Earth Engine authentication.
- **Copernicus token endpoint:** NOT CALLED. No HTTP status or token expiry was obtained.
- **Sentinel Hub Process endpoint:** NOT CALLED.
- **OData catalogue API:** no new request was made in this assessment. The previous acquisition report records earlier unauthenticated, metadata-only OData queries; those results are summarized below.
- No authenticated request, export, image download, or package installation occurred.

### Candidate regions (prior public catalogue metadata)

The earlier OData queries covered the proposed one-degree geographic windows, not MGRS tiles:

- **Bastar, 82-83 E / 19-20 N (`N19E082` geographic label):** 450 Sentinel-2 L2A 2021 product records; MGRS identifiers observed: `44QNG`, `44QNH`, `44QPG`, `44QPH`, `44QQG`, `44QQH`.
- **Eastern Arunachal, 92-93 E / 27-28 N (`N27E092` geographic label):** 1,101 catalogue matches; the earlier query returned 1,000 records, with identifiers observed: `46RCQ`, `46RCR`, `46RCS`, `46RDQ`, `46RDR`, `46RDS`, `46REQ`, `46RER`, `46RES`.

These are catalogue product records, not deduplicated unique acquisitions. They confirm only that L2A product records intersect the windows. They do not establish matching SCL/CLD/CLP coverage, clear-pixel percentages, ESA WorldCover v200 pixel distribution, class balance, or suitable area. Neither candidate is selected on counts alone.

## 4. Acquisition-method comparison

### A. Existing Sentinel Hub Process API

**Advantages:** Existing OAuth configuration and HTTPX dependency; historical date ranges; B04/B03/B02/B08; SCL/CLD at 20 m and CLP/CLM at 160 m; AOI TIFF output. The same processing request can access image and quality bands from the same L2A input collection.

**Gaps:** Current code does not request QA, mask cloud/shadow pixels, preserve exact per-observation provenance, or validate the returned GeoTIFF. Its date-only Process request does not bind to the product ID found by search. The 160 m CLP/CLM layers are coarse for a 10 m input; SCL/CLD are more suitable resolution options but still require documented resampling and per-observation compositing.

**Fit:** Closest to the current project integration, but not usable unchanged for the required independent test dataset.

### B. Copernicus Data Space OData product downloads

**Advantages:** Product-level identifiers, dates, footprints, and original Sentinel-2 L2A SAFE products support stronger per-granule provenance. Native B04/B03/B02/B08 and SCL are available within L2A products; local processing can preserve exact observation/mask pairing.

**Gaps:** Requires authorized token-based download; SAFE products are much larger than an AOI Process response. Cloud probability may require separate source products. More local storage, parsing, and compositing work is needed.

**Fit:** Strongest reproducibility when exact source granules and scene-level SCL are the priority, but heavier than Process API.

### C. Google Earth Engine

**Advantages:** The Sentinel-2 SR Harmonized, S2 Cloud Probability, and ESA WorldCover collections support a joined, region/date-filtered workflow. Cloud Probability is 10 m and is joined to matching Sentinel observations by `system:index`; shadow treatment can be performed before compositing. It is well suited to AOI compositing and export.

**Gaps:** This machine lacks the Earth Engine Python API, CLI, local credentials, and verified Cloud project. Installing the client requires approval; an authorized account/project and browser authentication are also required. Per-scene availability must still be checked.

**Fit:** Convenient for a reproducible cloud-screened composite, but is not available in the current environment and requires package/account/project setup.

## 5. Recommendation

Prefer **A, the existing Sentinel Hub Process API integration**, only if an in-place, narrowly scoped extension of its current acquisition logic is separately approved. The provider can supply historical L2A B04/B03/B02/B08 and same-input SCL/CLD/CLP/CLM; SCL/CLD at 20 m are more appropriate than the 160 m CLP/CLM for this use. The workflow must process the matching QA with each observation before compositing and preserve source-scene metadata.

The current `satellite_service.py` cannot meet these requirements unchanged. It would need changes to the existing client’s request and output/provenance handling; no such change was made. If application-service changes remain prohibited, do not claim that the existing integration is sufficient. OData is the fallback for exact SAFE provenance, while Earth Engine is the higher-level alternative only after package and project authorization.

Before any acquisition, verify access and provider quotas, then inspect exact matching QA availability, candidate WorldCover coverage/class balance, and estimated AOI processing/storage. Do not select either candidate yet.

## 6. Preservation and limits

- Downloaded files: **none**
- Test dataset or masks created: **none**
- Authentication/processing configuration changed: **no**
- `.env` values displayed or modified: **no**
- Packages installed: **no**
- YOLO, U-Net model files, FastAPI routes, frontend: **unchanged**
- Training, inference, forward pass, and GPU benchmark: **not run**

CDSE quota documentation describes account-specific request, processing-unit, and transfer limits. No quota status or paid-service requirement was checked because no authenticated API request was made.

## Final verdict

**BLOCKED**

The OAuth configuration is present and the user previously reported a successful local check, but no HTTP authentication result was independently obtained in this assessment. No authenticated historical request or matching QA query was made. Dataset acquisition must wait until access can be verified without exposing credentials and any required in-place service change is separately approved.
