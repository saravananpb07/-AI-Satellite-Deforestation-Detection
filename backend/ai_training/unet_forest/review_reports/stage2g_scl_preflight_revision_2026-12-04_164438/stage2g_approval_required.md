# Stage 2G Phase B — Revised approval plan

**Revision:** This plan supersedes the earlier Phase B proposal with a 10,000-request aggregate cap. The prior proposal was not executed; no raster requests have been made for Phase B. This revised plan requires fresh explicit approval.

## Proposed scope

- **Observation:** Bastar only, Earth Search C1 item `S2B_T44QNG_20210224T050117_L2A`, product `S2B_MSIL2A_20210224T045759_N0500_R119_T44QNG_20230603T034756.SAFE`.
- **Sampling frame:** Full exact-item COG footprint; no administrative AOI polygon was supplied.
- **Assets:** B02, B03, B04, B08, and SCL only. URLs, object sizes, and raster metadata remain unchanged from the [Phase A manifest](../stage2g_scl_preflight_2026-12-04_164030/asset_and_access_manifest.csv).
- **Sampling:** At most 16 stratified non-overlapping 256 × 256 image windows and matching 128 × 128 SCL windows.
- **Method:** In-memory bounded COG range/window reads; no image, mask, or patch file saved.
- **SCL policy:** Preserve categorical classes; treat 0, 1, 2, 3, 7, 8, 9, 10, 11 as excluded/uncertain; retain 4, 5, 6 only as clear candidates and report water separately. Nearest-neighbour only if mapping SCL categories to the 10 m grid.
- **Existing patch screen:** Read-only 256 × 256 candidate windows and existing 90% valid-pixel threshold. No patch generation or change to split/buffer rules.

## Revised hard limits

| Limit | Maximum |
|---|---:|
| Bytes per HTTP range response | 1,048,576 bytes (1 MiB) |
| B02 bytes / per-asset requests | 33,554,432 bytes (32 MiB) / 2,000 |
| B03 bytes / per-asset requests | 33,554,432 bytes (32 MiB) / 2,000 |
| B04 bytes / per-asset requests | 33,554,432 bytes (32 MiB) / 2,000 |
| B08 bytes / per-asset requests | 33,554,432 bytes (32 MiB) / 2,000 |
| SCL bytes / per-asset requests | 1,048,576 bytes (1 MiB) / 2,000 |
| Aggregate bytes across all five assets | 135,266,304 bytes (129 MiB) |
| **Aggregate HTTP requests across all five assets** | **200** |
| Maximum sample windows | 16 |
| Persistent raster storage / raster temp files | 0 bytes |
| Proposed process memory ceiling | 67,108,864 bytes (64 MiB) |

The five per-asset request ceilings remain unchanged; the **200 total-request ceiling is the stricter aggregate limit** and applies across all assets combined. Stop when any per-asset byte/request cap, aggregate byte cap, aggregate request cap, or window cap is reached. Never relax a cap automatically.

Every range response must be HTTP 206 with an exact matching `Content-Range`, matching `Content-Length`, and the expected object size. Stop on HTTP 200/ignored range, redirect, authentication/payment/requester-pays response, unexpected metadata, decoding/alignment failure, or any limit.

**Coverage warning:** Existing Stage 2D records used 123 requests each for B02/B03/B04/B08 and 122 for SCL to read one matched 32 × 32 imagery / 16 × 16 SCL center window (614 requests total). The revised 200-request aggregate cap is below that historical single-window count. A complete five-asset sample, radiometry recheck, or any SCL statistics are therefore **not guaranteed**; Phase B must stop at 200 and report incomplete/UNKNOWN results rather than retry, optimize by exceeding the cap, or increase it. The 16-window limit remains a maximum, not a promise.

## Required radiometry compatibility checks

For each reflectance asset, inspect and record its actual asset metadata and compare it with the previously reported Stage 2D values and the frozen model preprocessing:

| Asset | Prior Stage 2D scale | Prior Stage 2D offset | Phase B check |
|---|---:|---:|---|
| B02 | 0.0001 | -0.1 | Verify reported scale/offset; document effective DN-to-reflectance formula and compatibility with frozen normalization. |
| B03 | 0.0001 | -0.1 | Verify reported scale/offset; document effective DN-to-reflectance formula and compatibility with frozen normalization. |
| B04 | 0.0001 | -0.1 | Verify reported scale/offset; document effective DN-to-reflectance formula and compatibility with frozen normalization. |
| B08 | 0.0001 | -0.1 | Verify reported scale/offset; document effective DN-to-reflectance formula and compatibility with frozen normalization. |

The existing normalization implementation scales stored DNs by 0.0001 without applying a per-band offset; the saved NIR statistics must remain frozen. Existing Stage 2D metadata reports scale `0.0001` and offset `-0.1` for each of the four C1 reflectance bands. Reuse those recorded values where possible; any fresh scale/offset metadata reads must use the same range-backed opens and count toward the 200 aggregate request cap. Record compatibility as **PASS**, **FAIL**, or **UNKNOWN** for each band. These checks are metadata/preprocessing compatibility checks only: they do not authorize training, inference, reflectance-based analysis, or changes to normalization/configuration. If the reported metadata differs or compatibility cannot be established, report the issue and stop before any future model input or dataset preparation.

## Restrictions retained

- No `CLD_20m`, WorldCover, label assets, other observations, or other regions.
- No complete SAFE or raster download; no response may exceed the range cap.
- No persistent imagery, mask, patch, or dataset output.
- No dataset, label, split, normalization, model, checkpoint, backend, frontend, or credential changes.
- No training, inference, or GPU benchmark; no package installation.
- Never infer forest/non-forest labels from SCL. Bastar forest/non-forest target percentages remain **UNKNOWN** because matching WorldCover access is excluded.

## Expected results and limits

If caps permit, report observed SCL class counts, sample-level clear/invalid percentages, per-band and common-valid coverage, 90%-threshold candidate-window counts, and per-band radiometry compatibility. Label any across-window summary as a **stratified sample estimate**, not a scene-wide statistic. Exact scene-wide clear percentage and exact patch yield are not authorized or supported.

## Approval required

The earlier approval applies to the superseded plan and is not approval for this revised request cap. Please explicitly approve or decline this exact revised plan, including the **200 aggregate HTTP request maximum** and the risk that this may not complete even one matched five-asset sample. No raster request will be made before fresh approval.
