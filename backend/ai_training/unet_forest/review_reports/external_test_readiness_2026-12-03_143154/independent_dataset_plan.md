# Independent test dataset preparation plan

Status: design only; no data acquisition or preparation performed.

## Data contract

- **Geography:** choose a verified candidate window from `independent_test_areas.md`. Must be outside the complete N11E076 train, validation, and 256-pixel exclusion geography.
- **Temporal period:** use 2021 Sentinel-2 acquisitions and ESA WorldCover 2021 labels; use a half-open date interval from 2021-01-01 to 2022-01-01. Do not mix 2020 imagery into 2021 labels.
- **Image bands:** B04 red, B03 green, B02 blue, B08 NIR, exactly four bands.
- **Labels:** ESA WorldCover 2021 v200, binary forest target only where the original class is 10.
- **QA:** same-scene SCL/QA or a verified scene-linked cloud-quality product. Keep cloud validity separate from image nodata validity and forest labels.
- **Normalization:** load `normalization.json` from the training workspace; never estimate statistics from the test set.
- **Patch size:** 256 x 256. Store each patch's source product/scene provenance, source row/column or projected coordinates, transform, CRS, and validity statistics.

## Processing sequence

1. Query and download only after explicit user approval. Record product IDs, scene IDs, acquisition timestamps, tile IDs, processing baseline, QA source/version, and source URLs.
2. Read raster metadata before pixel processing. Parse actual band metadata and reject missing, duplicate, or incorrectly ordered bands. Confirm four input channels; do not trust filenames alone.
3. Convert source values to physical reflectance using product-specific scale/offset metadata. For Earth Engine harmonized SR the catalog scale is 0.0001; verify the selected source's own metadata before applying it.
4. Construct one target grid for the candidate area. Reproject/resample reflectance as continuous data and categorical WorldCover/SCL with nearest-neighbor. Record exact CRS, transform, dimensions, and pixel size. The existing training TIFF is EPSG:4326 with 0.0000833333-degree pixels (about 9.1 m east-west and 9.3 m north-south near 11 N), so a nominal “10 m” label alone is insufficient to establish identical ground sampling. Match the training ground sampling as closely as practical and document any residual difference.
5. Join QA to each exact observation by product/scene identity. Apply invalid/nodata, cloud, cirrus, shadow, defective-pixel and any approved snow exclusions per observation before compositing. Never use nodata-only validity as a cloud mask.
6. Composite only valid observations, and retain a separate valid-observation/cloud mask and observation-count/provenance information. If a cloud layer is missing or fails a scene join, mark those pixels invalid or stop; do not call them clear.
7. Align the WorldCover raster to the exact image grid and preserve raw classes. Generate the binary target from class 10 only. Build the final valid mask as a separate raster/array from reflectance nodata and approved QA rules.
8. Apply the frozen normalization from `normalization.json`: scale 0.0001, RGB means `[0.485, 0.456, 0.406]`, RGB standard deviations `[0.229, 0.224, 0.225]`, NIR mean `0.27475208745992935`, and NIR standard deviation `0.046997919360242356`. Apply the training policy: set all normalized channels to zero where the combined valid mask is zero. Do not recalculate any statistic on test imagery.
9. Cut 256 x 256 patches without moving the geographic boundary. Preserve source-coordinate metadata and validity/label summaries. Keep the test directory and patch index outside train/validation manifests; add a guard rejecting IDs or footprints intersecting train, validation, or buffer.
10. Write to a new versioned test-data directory that does not already exist. Never replace the current dataset or any report/checkpoint.

## Provenance to retain

For each raster and patch, record input paths/asset IDs, acquisition period, product versions, band order, scales/offsets, QA source and rules, cloud threshold (if any), CRS/transform, resampling, nodata values, output checksums, patch coordinates, WorldCover version, normalization file version/hash, and creation software versions. Keep any credentials out of manifests and logs.

## Known compatibility caveat

The existing ESA annual median composite's source-observation list and matching QA are absent locally. A new independently built clear-sky test composite can be prepared from public scene-level sources, but it is not the same processing product as the existing training image. Investigate matching source provenance or an aligned composite QA layer before claiming cloud-consistent train/test processing.

See `quality_assurance.md` for mandatory acceptance checks.
