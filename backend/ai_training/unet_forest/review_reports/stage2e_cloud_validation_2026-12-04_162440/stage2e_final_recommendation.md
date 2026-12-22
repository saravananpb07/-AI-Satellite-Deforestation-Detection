# Stage 2E Final Recommendation

Observation: Bastar `S2B_T44QNG_20210224T050117_L2A`  
Product: `S2B_MSIL2A_20210224T045759_N0500_R119_T44QNG_20230603T034756.SAFE`

## Required decisions

1. **Is CLD_20m scientifically usable for cloud masking? — UNKNOWN / not demonstrated.** The COG declares zero as nodata. Across 34 distributed 16×16 windows, 8,703/8,704 cells were declared nodata and only one non-nodata cell (value 1) was observed. Its scale, zero semantics, valid range, threshold meaning, and derivation are undocumented in the inspected provider metadata. Do not use this layer to label clear pixels yet.

2. **Is CLD_20m equivalent to ESA MSK_CLDPRB? — UNKNOWN.** No authoritative equivalence mapping or pixel-level comparison was established. Do not substitute it for `MSK_CLDPRB`.

3. **Is SCL independently usable for cloud/shadow exclusion? — PASS, with baseline-aware limits.** SCL is a valid, aligned 20 m classification layer. In the center sample, 2 pixels are class 4 (vegetation) and 254 are class 5 (not vegetated); no cloud or cloud-shadow classes occur. Use SCL as categorical first-pass QA, not as ground truth. Treat class 2 conservatively for this PB05.00 observation; it is absent from the sample.

4. **Are all six raster layers sufficiently aligned? — PASS geometrically; FAIL for complete QA coverage in the center window.** All six share EPSG:32644 and a common origin/extent, with 10 m imagery aligned to 20 m QA. In the center window, all four spectral bands and SCL are valid, but CLD_20m is nodata throughout; therefore the all-six common valid footprint is 0/256 there.

5. **Is this Bastar observation suitable for further independent test-area investigation? — PASS for further bounded investigation; UNKNOWN for test-set readiness.** The exact product identity is verified, all six assets decoded in the prior bounded test, spatial alignment passes, and SCL is usable. This single observation and limited sampling do not establish AOI-wide clear coverage, adequate 256×256 patch yield, or a complete independent test dataset.

6. **What is missing before preparing an independent test dataset?**
   - Resolve whether zero in CLD_20m is valid clear probability or nodata, and obtain authoritative scale/range/algorithm documentation or a permitted direct comparison with the original quality layer.
   - Confirm the exact PB05.00 SCL class-2 interpretation from baseline-specific documentation.
   - Obtain separate approval for any further imagery access, then quantify valid SCL/image coverage over a defined AOI without extrapolating these windows.
   - Verify AOI overlap, WorldCover class-10 mask alignment and class balance, spatial independence from existing training/validation regions, and the project's 256×256 patch-validity threshold.
   - Estimate patch yield from the approved AOI-wide masks before generating any dataset shards.

## Final status

**PASS** — bounded CLD and SCL reads completed with validated partial responses; the exact matched center window has a defensible SCL-only sample assessment and the six grids are geometrically aligned.  
**UNKNOWN** — CLD_20m cloud-probability semantics, nodata correctness, MSK_CLDPRB equivalence, scene-wide clear percentage, and scene-wide patch yield.  
**FAIL** — the center window does not have a complete six-layer valid footprint because CLD_20m is nodata for every sampled cell. The five-window B02 follow-up stopped at its safety cap and did not retain exact transfer counters; no further B02 reads were attempted.

No imagery beyond the approved Bastar observation was accessed. No full assets, patches, datasets, or model artifacts were created or modified. No training or inference was performed. Stop here pending separate approval for any further imagery access or dataset preparation.
