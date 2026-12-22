# Final Region Recommendation

**Assessment date:** 2026-12-04  
**Decision:** **Bastar remains provisionally preferred; multi-date validation and exact-product reproducibility are blocked.**

## Region decision

| Question | Finding |
|---|---|
| Which region is preferred on current evidence? | **Bastar, provisionally.** Its previously evaluated 2021-02-24 observation had 98.132969% combined-clear samples at 100 m, compared with 80.327243% for Eastern Arunachal's previously evaluated 2021-01-01 observation. Bastar also has 20 complete expected-tile groups whose every tile cloud metadata is ≤20%, versus 5 for Eastern Arunachal. |
| Does this establish Bastar is better across 2021? | **No.** Only one per-pixel observation per region has been assessed. Monthly per-pixel quality distribution was not measured. Catalogue cloud metadata is not a substitute. |
| Is either region geographically independent of the existing train/validation data? | **Yes, based on the prior split-footprint review.** Both candidate AOIs are geographically separate from the N11E076 train/validation footprint. |
| Is actual test-patch yield known? | **No.** A raster-level valid-pixel mask and patch-grid check are required. No actual 256 × 256 patch counts are available. |
| Can the Statistical API be used for exact-product QA? | **Not through the documented request/response semantics reviewed.** Sentinel-2 L2A selection is time-filtered/mosaicked; the API does not expose a product UUID selector or report source product IDs in its statistics response. |
| Is exact-product image acquisition ready? | **No.** Existing time-based Process API selection is not an exact OData UUID pin. No imagery was acquired. |

## Why the exact-product check blocks the requested multi-date phase

The existing catalogue manifest provides product UUIDs and per-tile metadata, but the official Sentinel Hub Statistical API request schema has no documented way to bind QA statistics to those exact OData product UUIDs. The request's `input.data[].id` is described by the provider as a caller-chosen data-source alias for evalscript references, not a scene/product selector. Statistical responses contain time intervals and aggregate values without source product IDs.

Therefore, issuing more narrow timestamp requests would repeat the previous ambiguity rather than solve it. This phase deliberately stopped before any new quality-statistics request.

## Suitability conclusion

- **Bastar is suitable to retain as the lead candidate for future independent-test planning**, given the current limited evidence.
- **Neither region is validated as a multi-date test dataset yet.** The current evidence cannot establish annual clear-scene availability, complete AOI coverage for every month, per-product QA matching, label alignment, or patch yield.
- **Do not begin imagery acquisition under this validation workflow** until product-specific provenance/selection can be demonstrated. Maintain Bastar's lead status as provisional, not as a final acquisition-ready decision.

## Next safe step

Without downloading data or making more statistical calls, ask Copernicus/Sentinel Hub support or consult the provider's current API documentation for a supported, non-download mechanism to bind exact OData product UUIDs to SCL/CLM/CLP statistics. If no such mechanism exists, stop and request a separate decision on whether to use product-specific QA assets through another authorized metadata/statistics route. Do not silently substitute time-only mosaic statistics or initiate imagery downloads.

## Evidence files

- `multi_date_quality_assessment.md` — documentation-based blocker and detailed findings.
- `monthly_quality_comparison.json` — monthly catalogue availability and prior baseline values, with unavailable pixel metrics explicit.
- `multi_date_scene_statistics.csv` — prior single-date baselines only; no new observation is presented as multi-date data.
- `exact_product_verification.csv` — 15 existing product rows with exact product-selection and QA-provenance status.

## Restrictions respected

No imagery or WorldCover raster downloads; no new Statistical API requests; no dataset or patch generation; no normalization/config/model/application changes; no installs, training, inference, or GPU benchmarking. No credentials or tokens were accessed or disclosed during this phase.
