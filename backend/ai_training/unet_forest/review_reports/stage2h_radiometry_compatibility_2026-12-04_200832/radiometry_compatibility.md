# Stage 2H - Local-only radiometry compatibility

## Scope and conclusion

This was a local-only metadata and implementation audit. It made no network requests, read no raster pixel/window values, changed no files, and did not recompute normalization.

**Status:** Likely same physical Sentinel-2 BOA reflectance convention, but represented with different GeoTIFF scale/offset metadata. **Apply the source-specific offset for Bastar before frozen normalization.** This conclusion should be confirmed against representative Bastar raw-DN values and provider documentation before implementation, because metadata alone cannot prove that an offset has not already been incorporated into stored values.

## Evidence

### Original 2021 training raster

Header inspection of [sentinel2_rgbnir_2021_N11E076.tif](/D:/Deforestation/backend/ai_training/source_data/sentinel2_rgbnir_2021_N11E076.tif) reported:

- 4 uint16 bands
- EPSG:4326
- nodata 0
- band scales: `0.0001, 0.0001, 0.0001, 0.0001`
- band offsets: `0.0, 0.0, 0.0, 0.0`
- band order in project metadata: B04, B03, B02, B08

The same scale and band order are recorded in [preparation_report.json](/D:/Deforestation/backend/ai_training/unet_forest/preparation_report.json), and no offsets are defined for the training raster.

The extraction implementation at [prepare_dataset.py](/D:/Deforestation/backend/ai_training/unet_forest/prepare_dataset.py:340) calls `sentinel.read(...)` and writes the returned raw uint16 values directly into NPZ shards at [prepare_dataset.py](/D:/Deforestation/backend/ai_training/unet_forest/prepare_dataset.py:355). The preparation report explicitly records `normalization_applied: false` at [preparation_report.json](/D:/Deforestation/backend/ai_training/unet_forest/preparation_report.json:145).

The runtime implementation first converts the stored DN array by `DN * 0.0001` at [normalization.py](/D:/Deforestation/backend/ai_training/unet_forest/normalization.py:50), then applies RGB and NIR means/std. The caller in [data.py](/D:/Deforestation/backend/ai_training/unet_forest/data.py:75) loads raw shard images and invokes `normalize_image`.

Therefore, the original raster pipeline never adds or subtracts an offset. It uses:

`reflectance_original = stored_DN * 0.0001`

### Bastar Stage 2G metadata

[raster_access_and_integrity.md](/D:/Deforestation/backend/ai_training/unet_forest/review_reports/stage2g_scl_validation_2026-12-04_165805/raster_access_and_integrity.md) records B02, B03, B04 and B08 as uint16 with scale `0.0001` and offset `-0.1`.

For GDAL/Rasterio metadata semantics, the physical value interpretation is:

`reflectance_bastar = stored_DN * 0.0001 - 0.1`

This is recorded for all four bands. SCL is a separate uint8 categorical 20 m asset with scale 1 and offset 0.

The Stage 2G source offset is a **distinct metadata-level convention from the original training raster's zero-offset convention**. It is not evidence by itself that the Bastar COG pixel values differ from Sentinel-2 physical reflectance.

## Stored DN versus metadata interpretation

The implementation in [normalization.py](/D:/Deforestation/backend/ai_training/unet_forest/normalization.py:50) currently ignores every raster offset and applies only:

`reflectance = image_dn.astype(np.float32) * normalization["reflectance_scale"]`

This is correct for a source that is already represented in the original zero-offset DN convention, but not directly for Bastar metadata as interpreted by GDAL/Rasterio.

For example:

- Original: stored DN `10000` maps to `1.0000` reflectance.
- Bastar, if applying the metadata formula: stored DN `10000` maps to `0.9000` reflectance.
- Equivalent physical reflectance `1.0000` is represented by Bastar DN `11000` under `(DN * 0.0001) - 0.1`.
- Thus, a shared physical value of `0.5` would be DN `5000` in the original convention and DN `6000` in the uncorrected Bastar metadata convention.

These examples illustrate scale/offset conventions; they are not measured Bastar pixel values.

## Same reflectance convention?

**Likely YES:** both use the Sentinel-2 BOA reflectance quantity and a 0.0001 scale. The difference is the offset encoding:

| Dataset | Stored-DN rule | Physical BOA reflectance |
|---|---|---|
| Original training raster | `R = DN * 0.0001` | `R = DN * 0.0001` |
| Bastar C1 metadata | Metadata formula | `R = DN * 0.0001 - 0.1` |

The original raster's zero offset confirms that its pipeline contains no Sentinel-2 offset adjustment. It does not prove that the physical source was generated differently from Bastar; both metadata forms can represent the same BOA quantity under different affine encodings.

## Whether the Bastar offset is already incorporated

**Original data:** NO offset is incorporated through preprocessing. `prepare_dataset.py` stores raw uint16 values, and `normalize_image` applies scale only. This is confirmed.

**Bastar data:** UNKNOWN without representative raw stored-DN values or provider metadata semantics. Metadata reports `DN * 0.0001 - 0.1`, but if Earth Search has already postprocessed/stored values into a zero-offset convention, applying -0.1 again would be incorrect.

No raster pixel values were read in this Stage 2H review, per restriction.

## Frozen normalization compatibility

The frozen configuration at [normalization.json](/D:/Deforestation/backend/ai_training/unet_forest/normalization.json) uses:

- reflectance scale `0.0001`
- RGB means/std: ImageNet convention
- NIR mean `0.27475208745992935`
- NIR std `0.046997919360242356`

The NIR statistics were computed from original valid training pixels with `DN * 0.0001`, at [compute_normalization.py](/D:/Deforestation/backend/ai_training/unet_forest/compute_normalization.py:40). Therefore the statistical values are in physical reflectance units for the original zero-offset encoding.

**The frozen normalization remains mathematically compatible** with Bastar only if Bastar stored DNs are converted to the same physical reflectance convention before `(reflectance - mean) / std` is applied.

It is not compatible if Bastar DNs are fed directly through the current `DN * 0.0001` formula, because all Bastar values would be shifted +0.1 relative to the likely metadata formula.

## Recommended correction strategy

Do not implement it in this stage. The smallest defensible strategy is:

1. Preserve raw uint16 values and valid-mask handling.
2. Add explicit source-profile metadata: scale and offset for the current source.
3. Convert each source to physical reflectance with:

`reflectance = DN * source_scale + source_offset`

4. Use offset `0.0` for the original training raster.
5. For Bastar, use offset `-0.1` provisionally.
6. Only if a source profile or provider documentation proves that Bastar values are already offset-corrected, set its effective offset to `0.0` instead.
7. Apply the existing frozen RGB means/std and NIR mean/std after physical-reflectance conversion.
8. Then retain the current invalid-pixel policy: normalize, then set all channels to zero wherever valid_mask is zero.

Do not change [normalization.json](/D:/Deforestation/backend/ai_training/unet_forest/normalization.json), recompute its statistics, or modify the source rasters or preprocessing code under this stage.

## Unresolved uncertainties

1. Are Bastar C1 raw values already offset-corrected despite scale/offset metadata?
2. Is the Earth Search C1 asset's `-0.1` offset metadata applied by Rasterio as the storage affine formula or merely descriptive metadata?
3. What is the raw-DN distribution for representative valid B02/B03/B04/B08 pixels in Bastar?
4. Do provider documentation and the exact C1 asset product confirm the BOA reflectance formula?

These uncertainties require metadata/documentation and limited raw-DN confirmation, not a change to normalization or a data rewrite.
