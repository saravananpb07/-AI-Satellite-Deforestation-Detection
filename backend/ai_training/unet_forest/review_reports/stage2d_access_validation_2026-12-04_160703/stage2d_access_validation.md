# Stage 2D — Bastar Controlled Raster Access Validation

Date: 2026-12-04  
Observation: Bastar only, Earth Search Collection 1 item `S2B_T44QNG_20210224T050117_L2A`  
Exact source product: `S2B_MSIL2A_20210224T045759_N0500_R119_T44QNG_20230603T034756.SAFE`  
Outcome: **PASS for bounded access and raster decoding of all six approved assets. Cloud-probability semantics/equivalence: UNKNOWN.**

## Scope and safeguards

The approved Bastar C1 row in the prior matrix supplied the only asset URLs used. The C1 item’s `s2:product_uri` matches the exact N0500 SAFE product above. No other observation, region, collection, or fallback URL was used.

The window was centered within the tile and covered the same 320 m × 320 m ground area in all six assets:

- B02/B03/B04/B08: 32 × 32 pixels at 10 m; pixel window `col=5480,row=5480`.
- SCL/CLD_20m: 16 × 16 pixels at 20 m; pixel window `col=2740,row=2740`.
- Common projected window origin: approximately easting 554,780 m, northing 2,145,220 m in EPSG:32644.

An in-memory strict HTTP-range file opener was used with Rasterio 1.5.2 / GDAL 3.12.2. Each request sent `Range: bytes=start-end` and `Accept-Encoding: identity`; redirects were disabled, non-206 responses were closed unread, unbounded reads were refused, and the per-asset byte caps were below the full object sizes. GDAL disk cache and PAM sidecar output were disabled. No raster files were persisted.

## Transfer evidence

All 736 range GET responses returned **HTTP 206 Partial Content**, `Accept-Ranges: bytes`, and the expected GeoTIFF content type. For every response, `Content-Length` matched the requested range length, and `Content-Range` matched the requested offsets and reported object total. No 200/full-body, payment, authentication, or redirect response occurred.

The six assets’ advertised STAC sizes sum to 900,977,279 bytes. Exactly **6,110,389 bytes** were received across all range responses (0.6782% of that combined total). Per-asset byte totals and range counts are in `per_asset_validation.csv`; all totals are strictly below the corresponding full-object size and configured cap. The S3 ETags and Last-Modified values are recorded there. ETags were not treated as full-object checksums.

The provider did not return a requester-pays or payment-required response. The prior exact C1 item advertises `storage:requester_pays=false`; the AWS Open Data Registry also identifies the E84 bucket as non-requester-pays. This test did not invoke any paid service.

## Raster results

| Asset | Raster dimensions / resolution | CRS / transform | Type / nodata | Reflectance scale / offset | Decoded window values |
|---|---|---|---|---|---|
| B02 | 10980 × 10980 / 10 m | EPSG:32644; `(499980,10,0,2200020,0,-10)` | uint16 / 0 | 0.0001 / -0.1 | min 1393, max 2176 |
| B03 | 10980 × 10980 / 10 m | EPSG:32644; `(499980,10,0,2200020,0,-10)` | uint16 / 0 | 0.0001 / -0.1 | min 1487, max 2560 |
| B04 | 10980 × 10980 / 10 m | EPSG:32644; `(499980,10,0,2200020,0,-10)` | uint16 / 0 | 0.0001 / -0.1 | min 1513, max 3114 |
| B08 | 10980 × 10980 / 10 m | EPSG:32644; `(499980,10,0,2200020,0,-10)` | uint16 / 0 | 0.0001 / -0.1 | min 2579, max 4331 |
| SCL | 5490 × 5490 / 20 m | EPSG:32644; `(499980,20,0,2200020,0,-20)` | uint8 / 0 | Not applicable | 16 × 16 sample had codes 4 and 5 |
| CLD_20m | 5490 × 5490 / 20 m | EPSG:32644; `(499980,20,0,2200020,0,-20)` | uint8 / 0 | Not applicable | 16 × 16 sample was all 0; all sampled values equal declared nodata |

Each raster opened as a single-band GeoTIFF and the requested pixel window decoded successfully. The band identity is verified by the exact item asset URL/key (B02, B03, B04, B08, SCL, or CLD_20m); the TIFF band descriptions themselves were blank. The 10 m and 20 m grids share the same origin and extent, with the expected two-to-one pixel-size relationship.

Reflectance ranges above are stored uint16 values, not converted surface reflectance. Apply the reported `scale=0.0001` and `offset=-0.1` only in a separately approved processing step.

## Cloud QA interpretation

The official C1 STAC collection describes the `cloud` asset only as **“Cloud Probabilities”**, with 20 m resolution, uint8 type, and nodata 0. The item and collection metadata inspected here do not specify a probability scale/valid range, threshold convention, generation algorithm, or a mapping to ESA `MSK_CLDPRB`. The allowed C1 row does not include an `MSK_CLDPRB` asset.

The sampled 16 × 16 cloud window contains only value 0, which the asset metadata declares nodata. It therefore supplies no valid cloud-probability sample for this window. **Treating `CLD_20m.tif` as equivalent to ESA `MSK_CLDPRB` is UNKNOWN and is not justified by the available documentation or this test.** No cloud threshold or clear-pixel claim is made.

## Limitations

- Only one 320 m × 320 m window from one Bastar observation was read; these results do not characterize the full tile, the year, or Eastern Arunachal.
- Range/COG access and decoding passed, but the original ESA `MSK_CLDPRB` was not retrieved or compared.
- The STAC ETags are metadata, not verified content hashes; no full-file checksum was computed.
- No patch creation, dataset change, training, inference, or application modification was performed.

## Source references

- Approved Bastar asset row: `review_reports/exact_asset_access_comparison_2026-12-04_155521/asset_url_and_access_matrix.csv`
- Exact C1 STAC item: https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a/items/S2B_T44QNG_20210224T050117_L2A
- C1 STAC collection/item-asset metadata: https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a
- AWS Open Data COG dataset terms: https://registry.opendata.aws/sentinel-2-l2a-cogs/
- Sentinel data legal notice: https://sentinel.esa.int/documents/247904/690755/Sentinel_Data_Legal_Notice
