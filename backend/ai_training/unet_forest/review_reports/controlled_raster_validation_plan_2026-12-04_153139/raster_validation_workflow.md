# Exact-Product Raster Validation Workflow

This workflow is a proposed sequence for a later, explicitly approved validation. Nothing in this workflow has been executed on raster content.

## 1. Acquire with provenance (approval required)

- Use the exact product UUID, SAFE name, granule and relative asset paths in `exact_product_asset_manifest.csv`.
- Retrieve only the 12 individual assets (six per region) through the official OData product Nodes route; do not call the whole-product archive `$value` route.
- Record the UUID, asset path, metadata byte length, actual byte length, HTTP result, retrieval timestamp and SHA-256. Keep original JP2 files immutable.
- If per-file retrieval is unsupported, blocked, or requires broader access than expected, stop. Do not switch to full-SAFE downloads without approval.

## 2. Verify raster metadata and exact association

For every asset, open read-only with already installed raster tooling and record:

- readability, format, dimensions, data type, band count and nodata/mask metadata;
- CRS, affine transform, pixel size, bounds and spatial overlap;
- agreement between each product UUID / SAFE path / tile / acquisition time and the asset inventory.

Require the four reflectance bands to have identical projection, dimensions and transform. Confirm SCL and `MSK_CLDPRB_20m` are from the same product granule and overlap the 10 m band footprint. Reject unexpected grids or mismatched identities; do not silently warp spectral bands to force a match.

The expected grid sizes in `storage_estimation.json` are estimates only. Actual metadata is authoritative.

## 3. Align QA and create an in-memory validity mask

- Reference the B04 10 m grid for comparison. Resample SCL with nearest-neighbor; resample the 20 m cloud-probability layer with nearest-neighbor so thresholding preserves its source-cell classes/values. Upsampling does not make the QA natively 10 m.
- Read and document cloud-probability scale/range before selecting a threshold. A proposed initial analysis is to compare clear yields at thresholds 20, 40 and 60 on a verified 0–100 scale; do not apply these thresholds if metadata shows a different encoding.
- Require valid reflectance in all four bands. Exclude nodata/out-of-coverage pixels and documented saturated/defective detector pixels where the associated mask semantics support that interpretation.
- Define conservative clear pixels as valid data, SCL in `{4,5,6}`, and cloud probability below the chosen threshold. This excludes SCL cloud shadow (3), cloud (8,9), cirrus (10), snow (11), unclassified/saturated/nodata classes, and also excludes dark-area class 2. Report any alternative policy separately; do not mix the earlier Process API CLP/CLM results with this product-native QA.

## 4. Statistics and patch-yield estimate (no patch creation)

Compute counts within only the intersection of the product footprint and candidate AOI:

- data-valid percentage = valid reflectance pixels / pixels in the covered AOI intersection;
- clear percentage = clear pixels / pixels in the covered AOI intersection;
- report cloud, cirrus, shadow, snow and invalid/nodata rates separately from SCL/QA classes, avoiding overlap double-counting.

Estimate (do not generate) 256 × 256 candidates on the existing project convention of 256-pixel stride. Count grid-aligned windows in the covered AOI intersection and retain only windows meeting the project's 90% valid-pixel criterion. State the maximum geometric slot count separately from the QA-filtered estimate. One tile per region cannot establish full-AOI patch yield; full coverage requires the remaining same-date MGRS tiles.

## 5. Preserve source and report

Keep all source JP2s unchanged. Write any later outputs only into a new approved staging/report directory. Record parameters, software versions, masks, threshold sensitivity and exact source hashes. Do not write to the existing model, training dataset, source rasters or normalization files. No patch files, training inputs, model inference, or training run are part of this validation.
