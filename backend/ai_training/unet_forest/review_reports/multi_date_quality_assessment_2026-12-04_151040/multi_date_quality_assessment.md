# Multi-Date Validation and Exact Product Verification

**Assessment date:** 2026-12-04  
**Project:** `D:\Deforestation`  
**Result:** **BLOCKED before additional Statistical API requests**

## Executive summary

The official Sentinel Hub Statistical API does **not** document a way to pin a Sentinel-2 L2A request to an individual Copernicus OData product UUID. Its Sentinel-2 filtering schema supports `timeRange`, `mosaickingOrder`, and `maxCloudCoverage`; it does not define a product UUID filter. The shared `input.data[].id` field is a user-chosen datasource alias for data fusion, not an item/product ID. The Statistical API response returns aggregate results by time interval and does not include source product identifiers.

Therefore, a timestamp-only request cannot establish that its SCL/CLM/CLP results belong to a specific listed tile product/version. The earlier one-second-window requests remain **acquisition-time matched, not exact-product verified**. Per the requested stop condition, **no additional Statistical API requests were made** and no imagery was downloaded.

The existing 2021 catalogue manifest was recounted for monthly acquisition/orbit availability, expected MGRS-set completeness, and low tile-cloud metadata. This is catalogue context only: it is not per-pixel cloud quality, does not verify each month's union footprint, and cannot determine actual patch yield. The prior 100 m single-date comparison still favors Bastar, but this phase does not establish a multi-date quality winner.

## Exact product identity and QA binding

### Provider/API finding — **VERIFIED from official API documentation**

1. **Catalog identity is product-specific.** The existing OData manifest records product UUID, product name, acquisition timestamp, MGRS tile, platform, relative orbit, processing baseline, tile cloud metadata, and prior OData footprint-intersection/union results for the 15 products in the two previously evaluated groups.
2. **Statistical filtering is not product-specific.** The official OpenAPI defines Sentinel-2 L2A `dataFilter` fields as `timeRange`, `mosaickingOrder`, and `maxCloudCoverage`. It does not expose a product UUID selector.
3. **The `id` property is not a product UUID.** Sentinel Hub's Data Fusion documentation defines `input.data[].id` as an identifier chosen for that input so it can be referenced by an evalscript datasource. It does not select a STAC/OData scene or tile product.
4. **Statistics response provenance is insufficient for exact binding.** The documented response provides status, geometry pixel count, time intervals, and output statistics; it has no source product/tile UUID field. The Statistical API documentation also describes time-interval processing as mosaicked data, so a narrow time interval alone is not proof of a particular product version or tile.
5. **Matching QA at exact product level is thus not verified.** SCL, CLM, and CLP can be requested as Sentinel-2 L2A layers for a time-filtered observation, but their use by the Statistical API is not attributable to each OData product UUID from the response.

### Per-product audit from the existing manifest

The requested `exact_product_verification.csv` contains the 15 rows from the prior selected-scene manifest with product IDs, acquisition timestamps, MGRS tile, relative orbit, baseline, prior footprint status, documented band support, QA layers, and explicit exact-product/statistics status. Product identities and metadata are **VERIFIED from the prior OData manifest**; their association to a particular Statistical API response is **UNVERIFIED**. Prior product-union AOI coverage was 100% for each selected acquisition group, but that does not make the Statistics API source-product-specific.

No new catalogue/Statistics API requests were sent in this phase. Product metadata status refers to the existing, reviewed catalogue manifest, not a fresh 2026-12-04 product query.

## Multi-date testing status

| Requirement | Status | Result |
|---|---|---|
| Verify exact OData product IDs and metadata | **VERIFIED from existing manifest** | 6 Bastar and 9 Eastern Arunachal product rows across the prior selected acquisition groups. |
| Pin Statistics API calls to those exact product IDs | **NOT SUPPORTED by the documented request schema** | No product UUID filter in Sentinel-2 L2A filtering fields; no source IDs in the response. |
| Use matching SCL/CLM/CLP for individual tile products | **UNVERIFIED** | Previous statistics were time-window based and mosaicked; no product-level binding. |
| Select representative dates across months | **NOT PERFORMED** | Stopped before selecting dates for additional quality calls because exact identity cannot be established. |
| New per-date quality statistics | **NOT PERFORMED** | Zero additional Statistical API requests this phase. |
| Monthly catalogue availability | **RECOUNTED** | See `monthly_quality_comparison.json`; counts derive from the existing 2021 manifest. |
| Monthly cloud/clear distribution | **UNVERIFIED** | No additional product-bound statistics. |
| Actual 256 × 256 valid patch yield | **UNVERIFIED** | Requires spatial raster masks and patch-level validity checks. |

### Monthly catalogue availability (not pixel quality)

The exact acquisition/orbit-group counts, complete expected MGRS-set counts, and count of complete groups where every tile has cloud metadata at or below 20% are in `monthly_quality_comparison.json`.

| Month | Bastar acquisition groups | Bastar complete tile-set groups | Bastar complete groups with all tile cloud metadata ≤20% | Eastern Arunachal acquisition groups | Eastern Arunachal complete tile-set groups | Eastern Arunachal complete groups with all tile cloud metadata ≤20% |
|---|---:|---:|---:|---:|---:|---:|
| Jan | 6 | 6 | 3 | 13 | 7 | 2 |
| Feb | 5 | 5 | 4 | 11 | 5 | 0 |
| Mar | 7 | 7 | 3 | 12 | 6 | 1 |
| Apr | 6 | 6 | 4 | 12 | 6 | 0 |
| May | 6 | 6 | 1 | 13 | 7 | 0 |
| Jun | 6 | 6 | 1 | 12 | 6 | 0 |
| Jul | 6 | 6 | 0 | 12 | 6 | 0 |
| Aug | 6 | 6 | 0 | 13 | 6 | 0 |
| Sep | 6 | 6 | 0 | 12 | 6 | 0 |
| Oct | 6 | 6 | 1 | 12 | 6 | 0 |
| Nov | 6 | 6 | 1 | 12 | 6 | 1 |
| Dec | 7 | 7 | 2 | 12 | 6 | 1 |
| **2021 total** | **73** | **73** | **20** | **146** | **73** | **5** |

“Complete tile set” means a group has catalogue rows for all six Bastar or nine Eastern Arunachal expected AOI-intersecting MGRS IDs. It does **not** verify the product-footprint union for every acquisition date. Tile cloud metadata is product-level metadata, not AOI-level per-pixel QA. The count of 5 Eastern Arunachal groups follows a recount of the source CSV; an earlier narrative value of 7 was inconsistent with those rows.

## Quality metric definitions retained from the prior assessment

No new observations were evaluated. If a valid exact-product method is established later, preserve the prior classification but report independent layers separately:

- **Combined clear:** SCL in `{4,5,6}` and CLM=0 and CLP<102/255, with dataMask valid. SCL class 2 is excluded as dark/topographic shadow for the 2021 observations.
- **SCL cloud:** classes 8/9 only.
- **SCL cirrus:** class 10.
- **SCL cloud shadow:** class 3.
- **SCL dark/topographic shadow:** class 2, separate from cloud shadow.
- **SCL snow/ice:** class 11.
- **SCL water:** class 6.
- **Invalid/no-data:** dataMask-invalid AOI samples; do not treat pixels outside an AOI polygon but inside its bounding rectangle as AOI invalids.
- **Missing QA:** report SCL class 0, CLM value 255, and CLP missing status separately.
- **CLM cloud and CLP ≥40%:** separate QA indicators that may overlap SCL cloud/shadow classes; do not sum them with SCL percentages.

For consistency, the prior statistics used a 100 m UTM grid and nearest-neighbor resampling. SCL is natively 20 m; CLP and CLM are natively 160 m. Any future 100 m comparison remains a coarse statistical comparison, not native 10 m QA or patch-scale evidence.

## Prior single-date baseline (not a multi-date result)

| Region | Date | Combined clear at 100 m | SCL cloud 8/9 | SCL cirrus 10 | SCL cloud shadow 3 | SCL dark shadow 2 | SCL snow 11 | SCL water 6 | AOI invalid/no-data | CLM cloud | CLP ≥40% | Product union footprint |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Bastar | 2021-02-24 | 98.132969% | 0% | 0.000172% | 0% | 0.146110% | 0% | 1.107773% | 0% | 0% | 0.000859% | 100% |
| Eastern Arunachal | 2021-01-01 | 80.327243% | 0.242349% | 0% | 0.067630% | 11.960495% | 6.515599% | 0.160001% | 0% | 0.589438% | 1.100410% | 100% |

Percentages above are from the prior aggregate response and use the prior `geometryPixelCount` denominator. The cloud/quality rows are distinct measures and overlap; they must not be summed. The previous request used a one-second acquisition-time filter and the response did not pin the listed OData IDs.

## Independent geography and patch yield

The existing train/validation footprint is the N11E076 region. The previous spatial-split review found both Bastar and Eastern Arunachal geographically non-overlapping with that source and its train/validation partitions. This independence finding remains **VERIFIED from that prior spatial review**; it is not a pixel-quality result.

No actual 256 × 256 patch counts can be inferred from catalogue metadata or 100 m aggregate statistics. Spatial distribution of clouds, shadows, nodata, and label classes inside candidate patches is unknown. Actual potential valid patch yield is therefore **UNVERIFIED**, not zero and not an estimate.

## Decision

- **Bastar remains the provisional preferred candidate**, because its one previously evaluated observation had higher 100 m combined-clear coverage than Eastern Arunachal, and its catalogue manifest has more complete-tile, low-cloud-metadata groups.
- This is **not a conclusive multi-date ranking**. No additional pixel-quality observations were tested.
- **Exact-product imagery acquisition is not technically reproducible through the documented current Sentinel Hub Statistical/Process API filtering path** based on the verified schema and response. The Process API uses time/mosaic filters too; its `input.data[].id` is a datasource alias, not an OData product UUID.
- **Stop condition met:** no imagery download, test-set preparation, or further quality-statistics request was attempted.
- Do not declare either candidate ready for acquisition until an approved provider-supported exact-product/provenance mechanism can be demonstrated without downloading imagery. Otherwise keep the prior Bastar recommendation provisional and label product-specific QA unverified.

## Official documentation checked

- Sentinel Hub Statistical API overview: https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Statistical.html
- Statistical API examples: https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Statistical/Examples.html
- Current Sentinel Hub OpenAPI definition: https://docs.sentinel-hub.com/api/latest/reference/openapi.v1.yaml
- Data Fusion input `id` semantics: https://docs.sentinel-hub.com/api/latest/data/data-fusion/
- Copernicus OData catalogue/product identifiers: https://documentation.dataspace.copernicus.eu/APIs/OData.html

## Scope and preservation

- Zero new Statistical API requests; no authentication request was needed.
- No satellite imagery or WorldCover raster downloads.
- No dataset, patch, normalization, model, configuration, backend, or frontend changes.
- No package installation, training, inference, or GPU benchmarking.
- All five requested files were created in this new versioned report folder; no previous report was overwritten.
