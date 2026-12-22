# Stage 2F final decision

## Direct answers

1. **What does `CLD_20m` represent?**  
   The exact C1 item and upstream asset mapping identify it as a 20 m cloud-probability quality layer sourced from the L2A SAFE quality path `qi/CLD_20m.jp2`. Copernicus documentation supports that L2A processing produces probabilistic cloud/snow quality information alongside SCL. This is not evidence that Element84 generated it with s2cloudless. The exact processor revision, formula, stored numerical range, scale, and offset are **UNKNOWN**.

2. **Is CLD_20m reliable for cloud masking now?**  
   **No — not yet.** The public STAC metadata declares `uint8`, 20 m, and nodata `0`; the upstream `stactools` code explicitly assigns that nodata value. Neither source establishes whether source zero is invalid or valid zero cloud probability. The stored probability range/scale is not provided. Stage 2E's sampled windows were almost entirely declared nodata. Do not threshold this layer or treat zero as clear.

3. **Is CLD_20m equivalent to ESA `MSK_CLDPRB`?**  
   **UNKNOWN; no equivalence should be assumed.** No authoritative mapping, numeric encoding equivalence, or same-pixel validation was found.

4. **Is SCL independently usable for cloud/shadow exclusion?**  
   **Yes, as a conservative first-pass exclusion/ignore mask.** Exclude cloud, shadow, cirrus, and invalid classes; additionally treat class 2 as version-sensitive dark/ambiguous and class 7 as unclassified. SCL is categorical 20 m data: nearest-neighbour only when aligning it. It is not ground truth and does not guarantee a cloud-free 10 m image.

5. **Is the Bastar observation ready as an independent test area?**  
   **Suitable for further investigation; not yet validated as a test area.** Existing bounded evidence supports exact identity, raster readability/alignment in inspected windows, and availability of SCL. It does not establish scene-wide clear percentage, valid footprint, independent test coverage, or usable patch yield.

## Strategy recommendation

Use **SCL-only conservative masking as the interim strategy** for a future approved test-area investigation. Do not use the current `CLD_20m` asset operationally unless its zero/nodata semantics, stored probability encoding, and threshold are resolved from an authoritative producer specification or a controlled validation. If a separate cloud-probability cross-check is required, documented `s2cloudless` is a possible future option: its public code specifies probability output in `[0,1]`, but it requires ten Sentinel-2 bands, correct radiometric harmonization, and separate validation; it does not replace SCL shadow screening.

The machine-readable comparison is in [cloud_mask_strategy_comparison.csv](./cloud_mask_strategy_comparison.csv).

## Remaining blockers before preparing an independent test dataset

- An approved next-stage raster-access scope and AOI.
- Scene/AOI-scale valid-pixel and SCL class coverage, with an explicit minimum valid-pixel rule and cloud-edge policy.
- Validation of representative SCL cloud/shadow classifications and any extra buffer against inspected evidence.
- A resolved policy for the 20 m SCL-to-10 m relationship and nodata handling.
- WorldCover class-10 mask alignment, label validity, and class-balance checks.
- Patch-yield estimation and confirmation that spatial train/validation/test constraints remain independent.
- If CLD is to be used: authoritative source meaning, encoded range/scale/offset, zero semantics, threshold rationale, and evidence distinguishing it from `MSK_CLDPRB`.

## Stop condition and work not performed

Stage 2F stops here. No raster content, range requests, pixel samples, additional observations, downloads, patches, datasets, model operations, or code changes were performed. No package was installed. Do not proceed to Stage 2G or any dataset preparation without separate approval.

## Supporting reports

- [cloud_asset_semantics.md](./cloud_asset_semantics.md)
- [scl_classification_and_masking.md](./scl_classification_and_masking.md)
- [bastar_observation_readiness.md](./bastar_observation_readiness.md)
- [Stage 2E cloud validation](../stage2e_cloud_validation_2026-12-04_162440/stage2e_final_recommendation.md)
