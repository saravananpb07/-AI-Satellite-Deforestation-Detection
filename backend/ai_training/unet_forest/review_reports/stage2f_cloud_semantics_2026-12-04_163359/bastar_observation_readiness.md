# Bastar observation readiness for independent test-area preparation

## Decision

**PASS — suitable for further controlled investigation as a candidate observation.**  
**UNKNOWN — not yet ready to be declared a valid independent test dataset or to estimate scene-wide patch yield.**

This decision is about readiness for a future, explicitly approved validation step. It is not approval for additional raster access, patch extraction, dataset creation, training, or inference.

## Evidence already available

- Exact Earth Search item: `S2B_T44QNG_20210224T050117_L2A`.
- Associated SAFE product: `S2B_MSIL2A_20210224T045759_N0500_R119_T44QNG_20230603T034756.SAFE`; processing baseline `05.00`; expected CRS EPSG:32644.
- Stage 2D reported successful bounded access and geometric alignment of B02, B03, B04, B08, SCL, and CLD_20m for inspected windows. The reflectance assets are 10 m; SCL and CLD_20m are 20 m.
- Stage 2E found the matched center SCL window had 256/256 valid pixels: class 4 = 2 and class 5 = 254. The same center CLD_20m window had 256/256 pixels declared nodata.
- Across Stage 2E's 34 distributed CLD windows (8,704 pixels), 8,703 were declared nodata zeros and one non-nodata value was `1`.
- Stage 2E found zero common valid overlap across all six layers in the center window because CLD_20m was declared nodata there.

These are bounded samples and prior results, not Stage 2F sampling. No percentage from these windows may be extrapolated to the scene or AOI.

## What remains unknown

1. Whether CLD_20m zero is genuinely invalid in its source or a valid zero-probability value that the COG/STAC metadata declares nodata.
2. The CLD_20m stored probability range, scale, offset, algorithm version, threshold meaning, and equivalence (if any) to ESA `MSK_CLDPRB`.
3. Scene-wide SCL class distribution, cloud/shadow coverage, common valid footprint, clear-pixel percentage, and usable 256 × 256 patch yield.
4. Whether a chosen AOI has enough clear, spatially distributed 10 m pixels after conservative SCL exclusions and any justified buffer.
5. Pixel-level agreement with independently interpreted cloud/shadow references.
6. Exact target-label alignment, class balance, leakage controls, and split design for any future independent test dataset.

## Conservative next-stage policy

If a later stage is approved, SCL can be used as a first-pass image-quality exclusion mask. Exclude classes 0, 1, 3, 8, 9, 10, and 11; additionally keep class 2 (version-sensitive dark area) and class 7 (unclassified) out of the clear set. Do not equate SCL class 5 with a forest label. Treat water (class 6) as a clear observation for image quality, with its tree-cover target handled separately.

Keep the SCL grid categorical and use nearest-neighbour alignment only. The 20 m SCL grid cannot establish cloud-free conditions at 10 m cloud edges. Do not use current CLD_20m values or thresholds until the semantics in `cloud_asset_semantics.md` are resolved.

Before any independent dataset is prepared, a separately approved validation stage should establish the AOI, perform bounded scene-wide/stratified QA sufficient to measure SCL class and valid-pixel coverage, report thresholds and edge treatment, validate representative cloud/shadow decisions, and estimate patches under the existing spatial-independence constraints. WorldCover mask alignment and class balance must be checked independently. The Stage 2F report itself does not authorize any raster reads.

## Sources

- Existing project reports: `review_reports\stage2d_access_validation_2026-12-04_160703\` and `review_reports\stage2e_cloud_validation_2026-12-04_162440\`.
- [Exact Bastar Earth Search item metadata](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a/items/S2B_T44QNG_20210224T050117_L2A).
- [Copernicus processing documentation](https://sentiwiki.copernicus.eu/web/s2-processing).
