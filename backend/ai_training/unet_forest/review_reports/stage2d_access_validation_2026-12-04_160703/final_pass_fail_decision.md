# Stage 2D Final Pass/Fail Decision

**Observation tested:** Bastar only — `S2B_T44QNG_20210224T050117_L2A`, source product `S2B_MSIL2A_20210224T045759_N0500_R119_T44QNG_20230603T034756.SAFE`.

## Decision by requirement

| Check | Result | Evidence |
|---|---|---|
| Exact approved observation and asset URLs | **PASS** | All six URLs are from the approved Bastar row and map to the N0500 product via the matching C1 item `s2:product_uri`. |
| Provider payment / requester-pays stop condition | **PASS** | C1 item states `storage:requester_pays=false`; no payment/authentication response occurred. |
| Partial range retrieval | **PASS** | Every range GET returned HTTP 206 with matching `Content-Range` and `Content-Length`; `Accept-Ranges: bytes`. No response returned HTTP 200. |
| No full asset retrieval | **PASS** | 6,110,389 bytes total received versus 900,977,279 bytes combined object size. Per asset, bytes received were below both the reported object size and a strict cap. No raster files were persisted. |
| Raster decoding and basic metadata | **PASS** | All six requested windows decoded. CRS, dimensions, transforms, resolution, data type, nodata and reflectance scale/offset are recorded in the CSV. |
| 10 m spectral / 20 m QA grid relationship | **PASS** | Same EPSG:32644 origin and extent; 10 m and 20 m pixel grids have the expected 2:1 resolution relationship. |
| Useful CLD values in sampled window | **FAIL for this window** | All 256 sampled CLD_20m cells were 0, the declared nodata value. No valid cloud-probability sample was available in this window. |
| CLD_20m equivalence to ESA MSK_CLDPRB | **UNKNOWN** | STAC labels it “Cloud Probabilities” but does not document its algorithm, scale/threshold semantics, or equivalence. No `MSK_CLDPRB` asset was in the approved row, and no pixel comparison was possible. |

## Overall conclusion

**PASS — the controlled Bastar access test proved that all six approved C1 assets support bounded HTTP range reads and decode as rasters.** No full asset was downloaded.

**UNKNOWN — this does not establish that `CLD_20m.tif` can replace ESA `MSK_CLDPRB`.** The sampled CLD window was entirely nodata, and available official item/collection metadata are insufficient to establish semantic equivalence. Do not apply a cloud threshold or claim validated cloud masking from this test.

No other scene or region was accessed. No dataset patches, dataset or application modifications, model operations, or package installations were performed. Stop here pending separate Stage 2E approval.
