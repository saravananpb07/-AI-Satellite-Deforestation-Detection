# Stage 2G Phase B approval required

## No raster access is authorized by Phase A

Phase A used existing reports, STAC/access records, the dataset split report, `training_config.json`, and the frozen workspace-root `normalization.json`. It made no raster-byte request and accessed no image pixels. Creating this plan is not approval for Phase B.

## Proposed bounded Phase B scope

- **Observation:** Bastar only, exact Earth Search C1 item `S2B_T44QNG_20210224T050117_L2A`, product `S2B_MSIL2A_20210224T045759_N0500_R119_T44QNG_20230603T034756.SAFE`.
- **Sampling frame:** full C1 item footprint. No administrative AOI boundary was provided.
- **Exact assets:** B02, B03, B04, B08, and SCL only, using the exact URLs in `asset_and_access_manifest.csv`.
- **Explicit exclusions:** CLD_20m, all other assets/dates/regions, SAFE archives, and WorldCover/label assets.
- **Method:** in-memory COG range/window reads; at most 16 stratified non-overlapping 256 × 256 image windows and their corresponding 128 × 128 SCL windows. No image, mask, or patch file will be saved.
- **SCL policy:** keep categorical values; exclude/mark uncertain classes 0, 1, 2, 3, 7, 8, 9, 10, 11; retain 4, 5, 6 only as clear candidates and report water separately. Nearest-neighbour only for categorical alignment.
- **Patch screening:** read-only candidate-window assessment with the existing 256 × 256 size and 90% valid threshold; do not generate patches or change existing buffer/splits.

## Hard maximums requested for approval

| Limit | Maximum |
|---|---:|
| Bytes in any one HTTP range response | 1,048,576 bytes (1 MiB) |
| B02 | 33,554,432 bytes (32 MiB), 2,000 requests |
| B03 | 33,554,432 bytes (32 MiB), 2,000 requests |
| B04 | 33,554,432 bytes (32 MiB), 2,000 requests |
| B08 | 33,554,432 bytes (32 MiB), 2,000 requests |
| SCL | 1,048,576 bytes (1 MiB), 2,000 requests |
| Aggregate bytes across all five assets | 135,266,304 bytes (129 MiB) |
| Aggregate requests across all five assets | 10,000 |
| Persistent raster storage / raster temp files | 0 bytes |
| Proposed process memory ceiling | 67,108,864 bytes (64 MiB) |
| Sample windows | 16 maximum |

Every range must return HTTP 206 with exact `Content-Range` and matching `Content-Length`. Stop immediately on a redirect, HTTP 200/ignored range, payment/authentication response, decoding/alignment failure, or any cap. No cap may be relaxed without new approval.

These are ceilings, not a transfer target or guarantee that all 16 windows can be read. The 1 MiB SCL ceiling is below the advertised 3,328,046-byte object size; each reflectance ceiling is also far below its full object size. Phase B must stop if it cannot complete useful sampling within these limits.

## Expected evidence and limitations

If approved and the caps permit, outputs will include measured class counts, sample-level clear/invalid percentages, per-band and common-valid coverage, and candidate-window counts meeting the existing 90% threshold. Any aggregate across sampled windows will be labelled a stratified estimate, not a full-observation result. Exact scene-wide clear percentage and exact patch yield are not authorized or supported by this sampling plan.

Forest/non-forest label percentages and class balance for Bastar **cannot be calculated** because no matching WorldCover asset is included or approved, and SCL classes are not forest labels. The existing WorldCover configuration refers to a different area. Resolving this would require a separately specified and approved WorldCover asset scope; no such access is requested here.

The precise AOI boundary is unspecified. The existing training/validation geography is recorded in EPSG:4326; exact item/split nonintersection must be confirmed in a common CRS before making a patch-independence claim.

Stage 2D reports C1 reflectance scale 0.0001 and offset -0.1, while the existing normalization implementation scales stored DNs without applying a per-band offset. This does not affect planned SCL/nodata counts, but must be reconciled with the frozen training input pipeline before any future model input or dataset creation. Do not change the frozen normalization in this stage.

## Approval request

Please explicitly approve or decline this exact Phase B plan, including the 129 MiB aggregate ceiling, 10,000-request ceiling, 16-window maximum, and five-asset scope. Approval would authorize only the bounded read-only Phase B validation described here; it would not authorize WorldCover access, dataset/patch creation, application changes, training, or inference.
