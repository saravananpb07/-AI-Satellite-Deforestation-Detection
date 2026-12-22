# Stage 2G Phase B — Staged single-window approval plan

This staged plan follows the local-only feasibility review in `request_budget_feasibility.md`. It **supersedes** the 12,000-request / 16-window proposal. No Phase B raster request has been made; this plan requires fresh explicit approval.

## Scope

- **Observation:** Bastar only, Earth Search C1 item `S2B_T44QNG_20210224T050117_L2A`, product `S2B_MSIL2A_20210224T045759_N0500_R119_T44QNG_20230603T034756.SAFE`.
- **Assets:** B02, B03, B04, B08, and SCL only. Exact URLs and raster metadata are in the [unchanged Phase A manifest](../stage2g_scl_preflight_2026-12-04_164030/asset_and_access_manifest.csv).
- **Sampling:** Exactly one preselected central 256 × 256 image window with its corresponding 128 × 128 SCL window. Use image window `col=5376,row=5376,width=256,height=256` and SCL window `col=2688,row=2688,width=128,height=128`; the image window is aligned to the existing 256-pixel patch lattice and contains the earlier small center sample. This is a single-window validation only, not a spatially representative tile estimate.
- **Method:** In-memory bounded COG range/window reads; no image, mask, or patch file saved.
- **SCL policy:** Preserve categorical classes; exclude/mark uncertain classes 0, 1, 2, 3, 7, 8, 9, 10, 11; retain 4, 5, 6 only as clear candidates and report water separately. Nearest-neighbour only if mapping SCL categories to 10 m.

## Revised request and unchanged byte limits

| Limit | Maximum |
|---|---:|
| Bytes per HTTP range response | 1,048,576 bytes (1 MiB) |
| B02 byte / request ceiling | 33,554,432 bytes (32 MiB) / 200 requests |
| B03 byte / request ceiling | 33,554,432 bytes (32 MiB) / 200 requests |
| B04 byte / request ceiling | 33,554,432 bytes (32 MiB) / 200 requests |
| B08 byte / request ceiling | 33,554,432 bytes (32 MiB) / 200 requests |
| SCL byte / request ceiling | 1,048,576 bytes (1 MiB) / 200 requests |
| Aggregate bytes across all five assets | 135,266,304 bytes (129 MiB) |
| **Aggregate HTTP request-attempt ceiling** | **1,000** |
| Maximum sample windows | **1** |
| Persistent raster storage / raster temp files | 0 bytes |
| Proposed process memory ceiling | 67,108,864 bytes (64 MiB) |

**Basis:** the historical smaller matched sample consumed 614 requests (123 per reflectance band and 122 for SCL) for 32 × 32 imagery and 16 × 16 SCL. The 1,000-attempt cap provides 386 requests of headroom over that observed baseline, but the proposed 256 × 256 / 128 × 128 window may require more requests. Completion is not guaranteed. If any cap is reached, stop immediately and report partial results; do not retry beyond the cap, select another window, or increase a limit.

## Mandatory accounting for redirects and retries

Count every outbound HTTP attempt before sending it against both the 200 per-asset ceiling and the 1,000 aggregate ceiling. This includes successful requests, failed requests, redirects, metadata GETs, and retries. Redirects remain disabled: count a 3xx response and stop without following it. Disable automatic retries; any explicitly permitted retry consumes another request. Any response body bytes also count against the existing byte ceilings. No request or retry may be silently omitted from the ledger.

Every accepted range response must be HTTP 206 with exact matching `Content-Range`, matching `Content-Length`, and the expected object size. Stop on HTTP 200/ignored range, redirect, authentication/payment/requester-pays response, unexpected metadata, decoding/alignment failure, or any byte/request/window limit.

## Required four-band radiometry checks

Use the same bounded COG opens for B02/B03/B04/B08 and record scale, offset, and the effective stored-DN-to-reflectance formula for each. Existing Stage 2D metadata reports scale 0.0001 and offset -0.1 for each band. Compare these with the frozen training path, which scales stored DNs by 0.0001 without applying a per-band offset. Record **PASS**, **FAIL**, or **UNKNOWN** per band. Count any fresh metadata range requests in the same request and byte budgets; reuse existing recorded values where possible.

These are metadata and preprocessing-compatibility checks only. They do not authorize reflectance-based analysis, model input, training, or changes to normalization/configuration. Do not modify the frozen normalization. If compatibility is unresolved, report it and stop before any future model input or dataset preparation.

## Restrictions retained

- No CLD_20m, WorldCover/label assets, other dates, or other regions.
- No full SAFE/raster download; no response over 1 MiB.
- No persistent imagery, mask, patch, or dataset output.
- No dataset, label, split, normalization, model, checkpoint, backend, frontend, or credential changes.
- No package installation, training, inference, or GPU benchmarking.
- No forest/non-forest label claims from SCL.

## Approval required

The earlier 12,000-request / 16-window proposal is superseded. Please explicitly approve or decline this exact single-window plan, including the **1,000 aggregate attempt ceiling**, **200 attempts per asset**, unchanged byte limits, and the rule that redirects/failures/retries count within the caps. **Do not proceed until this plan is approved.**
