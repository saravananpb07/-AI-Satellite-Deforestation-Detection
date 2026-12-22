# Stage 2G — Local request-budget feasibility review

## Scope

Local-only review of the Stage 2D reports and request totals. No network request, raster-byte access, download, dataset change, patch creation, install, training, or inference occurred. The Stage 2D folder contains only the markdown report, per-asset CSV, and final decision; no raw request log, per-request range ledger, reader source, or GDAL debug trace was preserved.

## Evidence and explanation

The Stage 2D matched center sample used 32 × 32 pixels per 10 m band and 16 × 16 pixels for SCL. Its per-asset report records:

| Asset | Range GETs | Received bytes | Mean bytes / request |
|---|---:|---:|---:|
| B02 | 123 | 1,425,978 | 11,593 |
| B03 | 123 | 1,479,542 | 12,029 |
| B04 | 123 | 1,537,757 | 12,502 |
| B08 | 123 | 1,616,580 | 13,143 |
| SCL | 122 | 37,948 | 311 |
| **Five-asset total** | **614** | **6,097,805** | **9,931 overall** |

Stage 2D confirms all accepted reads were HTTP 206 with matching `Content-Range` and `Content-Length`; redirects were disabled and no redirect response occurred. The report does not break requests down by TIFF header/IFD, overview, tile block, or pixel data, and it does not report retry counts. Therefore:

- **Confirmed:** 614 range GETs were recorded for the complete five-asset matched sample.
- **Not established:** the precise cause of 123/122 requests per asset, the number of metadata versus image-block reads, or whether any retry attempts were made.
- **Likely but unverified explanation:** random-access COG decoding through Rasterio/GDAL involves multiple seeks/range reads for GeoTIFF metadata and compressed blocks; the very small average SCL response size is consistent with many small reads or request fragmentation. Without the per-request trace or reader implementation, this remains a hypothesis, not a confirmed root cause.

The recorded 614 requests are the evidence-based planning baseline for one complete matched sample, although it was much smaller than the proposed 256 × 256 image window. The realistic count for a larger window is **at least this observed baseline for the same access pattern, but otherwise UNKNOWN**; it may be higher depending on COG block layout and reader behavior.

## Calculation and recommendation

- One matched five-asset sample: **614 observed requests**.
- If 16 windows had the same request cost: `614 × 16 = 9,824` requests.
- Add 20% contingency for larger windows and range-reader variation: `9,824 × 1.20 = 11,788.8`.
- Round up to a practical aggregate cap: **12,000 HTTP request attempts**.
- Per-asset planning at 16 windows: 1,968 requests for each 10 m band (`123 × 16`) and 1,952 for SCL (`122 × 16`). A **2,500 per-asset request ceiling** gives approximately 20% per-asset planning headroom. The aggregate 12,000 cap remains controlling.

The 200-request cap cannot complete even the prior small matched sample and is not practical for the stated five-asset workflow. The recommended 12,000 is a planning ceiling, not a guarantee of 16 windows. If the cap is reached early, report the actual partial coverage and stop; do not extend it.

## Request accounting rule

Every outbound HTTP request attempt counts against both the applicable per-asset request ceiling and the 12,000 aggregate ceiling, including successful range GETs, failed attempts, redirects, metadata GETs, and retries. Increment the counter before sending the request. Redirects remain disabled; if a 3xx is returned, count it and stop without following it. Do not retry automatically. If a retry is explicitly made, it consumes another request and any received body bytes consume the existing byte budgets. No request may be hidden or excluded from the count.

## Exact revised scope requiring approval

- Bastar item `S2B_T44QNG_20210224T050117_L2A` only.
- B02, B03, B04, B08, and SCL only; exact URLs remain in the [unchanged Phase A manifest](../stage2g_scl_preflight_2026-12-04_164030/asset_and_access_manifest.csv).
- At most 16 stratified non-overlapping 256 × 256 image windows and corresponding 128 × 128 SCL windows.
- Existing byte limits remain unchanged: 32 MiB per reflectance band, 1 MiB SCL, 129 MiB aggregate, and 1 MiB per HTTP response.
- Proposed request limits: 2,500 per asset and 12,000 aggregate, with all attempts counted as above.
- Include B02/B03/B04/B08 scale-offset compatibility checks against the frozen training pipeline. Prior Stage 2D metadata reports scale 0.0001 and offset -0.1 for each; the current normalizer scales by 0.0001 without applying a per-band offset. Record the compatibility status per band; do not modify normalization.
- No CLD_20m, WorldCover/labels, other observations, patches, dataset changes, training, or inference.

The updated approval details and machine-readable limits are in `stage2g_approval_required.md` and `sampling_and_storage_budget.json` in this revision folder. Fresh explicit approval is required before any raster request.
