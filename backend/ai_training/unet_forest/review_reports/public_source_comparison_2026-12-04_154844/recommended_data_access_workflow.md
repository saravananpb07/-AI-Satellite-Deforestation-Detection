# Recommended Data-Access Workflow (Approval Required Before Imagery)

**Recommendation:** Use Earth Search STAC for exact scene discovery and its item-linked AWS COG assets as the preferred candidate. It matches both existing N0500 product names and provides same-item SCL with the required 10 m bands. This report does not authorize or perform imagery access.

## Why this route

The public Earth Search items resolve to:

- Bastar: item `S2B_44QNG_20210224_1_L2A`, product URI `S2B_MSIL2A_20210224T045759_N0500_R119_T44QNG_20230603T034756.SAFE`.
- Eastern Arunachal: item `S2A_46RCQ_20210101_1_L2A`, product URI `S2A_MSIL2A_20210101T043151_N0500_R133_T46RCQ_20230224T084621.SAFE`.

Each item's STAC metadata advertises B02/B03/B04/B08 as 10 m Cloud Optimized GeoTIFFs and an SCL asset at 20 m. Each asset is tied to the same item/product, so the acquisition can be kept exact. The STAC API supports spatial/date discovery, but all candidate results must be narrowed to the exact item/product URI before any read. Do not call a time-filtered median, mosaic, or composite an exact-product observation.

The AWS Open Data Registry currently says the L2A bucket is accessible without an AWS account. Its linked RODA readme still says the L2A bucket is Requester Pays. Anonymous object listings succeeded for the product-specific tile prefixes, but raster asset bytes and billing were intentionally not tested. Before using the raw JP2 bucket, resolve this current documentation discrepancy. Do not use the explicitly Requester Pays `sentinel-s2-l2a-zips` bucket.

Earth Engine is the fallback if same-acquisition cloud probability is mandatory: its documented `COPERNICUS/S2_CLOUD_PROBABILITY` collection can be joined to SR by `system:index`, but requires a Google Account and an authorized registered Cloud project. Planetary Computer remains secondary until target product identity, asset access/signing, and licensing are clarified.

## Minimum safe next step

Wait for explicit user approval. Once approved, perform only a bounded asset-access check against one chosen item and a small AOI window (not a full tile/SAFE download). Confirm anonymous access, HTTP status/range behavior, and whether the route incurs any account or requester-pays requirement before retrieving the remaining required assets. Do not proceed if the response requires credentials, a paid service, or unexpected full-file transfer without renewed approval.

## Proposed post-approval validation sequence

1. **Freeze the provenance key.** Record the exact STAC item ID, `s2:product_uri`, platform, MGRS tile, processing baseline, granule ID, acquisition time, and source item URL. For this project's candidate products, use the two exact item identities above. Retain the STAC item JSON as metadata only.
2. **Confirm exact items, not date mosaics.** Search by AOI and acquisition date only to discover results; then require an exact `s2:product_uri`/item-ID match. If there is no exact match, stop and report it rather than substituting another tile/date silently.
3. **Request only four reflectance assets and SCL.** Use the same item's B02, B03, B04, B08, and SCL asset links. Do not acquire other bands, a SAFE archive, an additional date, or WorldCover in this step. If using the raw JP2 objects instead of COGs, verify the expected bucket and exact tile/sequence object path first.
4. **Preserve source data.** Write any approved acquisitions only to a new isolated raw-data directory and use a separate validation workspace for derived outputs. Never overwrite source rasters or alter application code, existing datasets, split reports, checkpoints, or `normalization.json`.
5. **Validate grids and common coverage.** Read metadata and a bounded region; record CRS, dimensions, affine transform, nodata, pixel size, data type, and overlap for every band. Earth Search metadata reports the four reflectance bands on the same 10 m grid: EPSG:32644 for Bastar and EPSG:32646 for Eastern Arunachal. Verify those facts from actual COG windows before treating them as confirmed raster properties.
6. **Align quality without changing the source.** Keep the 10 m reflectance grid as the target. The same-item SCL is 20 m; resample it to 10 m with nearest-neighbour only in the separate validation workspace. If another continuous QA band is later approved, document its resampling separately. The audited Earth Search items do not expose MSK_CLDPRB, so do not claim a probability threshold was applied.
7. **Build a transparent validity mask.** Combine common valid-data/nodata masks for all four bands with SCL. Document the exact excluded SCL classes before counting. A conservative candidate is to exclude no-data (0), saturated/defective (1), cloud shadow (3), medium/high cloud (8/9), cirrus (10), and snow/ice (11); explicitly decide whether to exclude dark features (2) and unclassified (7), since those choices can remove valid forest or ambiguous pixels. Report class counts so the decision is auditable.
8. **Measure only the individual observation.** Calculate AOI pixel count, common valid pixel count, each excluded-category count, and clear-pixel percentage from raster values. Label the result as that exact observation, not annual cloud quality.
9. **Estimate patches without creating them.** Apply the existing patch geometry, independent-area constraints, and spatial buffer rules; compute candidate 256 × 256 windows and the agreed minimum valid-pixel fraction. Report estimates only. Do not write shards or add items to train/validation splits.
10. **Protect radiometry.** Earth Search records reflectance scale `0.0001`, offset `-0.1`, and `earthsearch:boa_offset_applied=true`. Compare actual source representation with the existing training pipeline and normalization before use. Do not double-apply offsets or recompute/update existing normalization statistics.
11. **Stop before model work.** This stage can establish asset and QA usability only. No training, inference, model evaluation, or dataset inclusion is authorized by this recommendation.

## Limitations and decision gates

- Exact STAC product identity and asset metadata are confirmed; successful raster download/decoding and pixel statistics are not.
- SCL is available from the exact observation. The audited STAC items do not provide same-item MSK_CLDPRB/cloud probability.
- AWS's official registry and linked RODA readme disagree on Requester Pays for the L2A bucket. Anonymous metadata listing is not proof of asset-byte access terms or absence of charges.
- The Earth Search COGs encode BOA offset metadata; normalization compatibility must be checked before interpreting reflectance or reusing model inputs.
- Spatial independence must still be checked against existing training/validation extents and buffers before either region is designated as a test region.
- A single acquisition cannot establish annual cloud coverage, temporal robustness, or model performance.

**Approval gate:** No imagery acquisition or validation has occurred in this investigation. Wait for explicit approval before the bounded COG/JP2 read test or any subsequent asset retrieval.
