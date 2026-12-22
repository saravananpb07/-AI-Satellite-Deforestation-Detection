# Stage 2F — Earth Search C1 `CLD_20m` semantics

## Scope and evidence

This is a documentation, public metadata, source-code, and prior-report review for the exact Bastar item `S2B_T44QNG_20210224T050117_L2A` (product processing baseline `05.00`). No raster asset, raster window, range, or image pixel was accessed for Stage 2F. No project data or code was changed.

Evidence reviewed:

- The exact Bastar item and its STAC properties: [Earth Search item metadata](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a/items/S2B_T44QNG_20210224T050117_L2A).
- Earth Search's [Sentinel-2 C1 collection documentation](https://raw.githubusercontent.com/Element84/earth-search/main/docs/collections/sentinel-2-l2a.md), which describes C1 COGs as generated from ESA/Sinergise JPEG2000 source assets.
- The public [stactools Sentinel-2 asset-path constants](https://github.com/stactools-packages/sentinel2/blob/main/src/stactools/sentinel2/constants.py) and [STAC asset construction code](https://github.com/stactools-packages/sentinel2/blob/main/src/stactools/sentinel2/stac.py).
- Copernicus [Sentinel-2 processing documentation](https://sentiwiki.copernicus.eu/web/s2-processing) and [product description](https://sentiwiki.copernicus.eu/web/s2-products).
- Existing Stage 2E reports under `review_reports\stage2e_cloud_validation_2026-12-04_162440\`, plus Stage 2D and Stage 2C evidence.

## Findings

| Property | Result | Evidence / qualification |
|---|---|---|
| Asset role | **PASS — cloud-probability quality asset by published metadata.** The exact item labels the asset “Cloud Probabilities”; the upstream STAC code assigns the `cloud` role. | Exact item metadata and `stactools` cloud-asset branch. |
| Upstream source | **PASS — derived from the product's L2A SAFE quality asset, not shown to be an E84-generated s2cloudless product.** The `stactools` asset-path constants map the cloud layer to `qi/CLD_20m.jp2`; Element84 says C1 COGs are generated from ESA/Sinergise JP2s. | This establishes the source path and conversion provenance. The exact deployed pipeline dependency revision and every pixel-value conversion step are **UNKNOWN**. |
| Upstream algorithm family | **SUPPORTED, version/formula UNKNOWN.** Copernicus describes L2A Scene Classification processing as producing SCL plus probabilistic cloud/snow quality information. This supports interpreting this as an L2A/Sen2Cor-family quality output. It does not establish the exact algorithm revision, formula, or numerical encoding for this COG. | Copernicus processing and product documentation; exact product processor version was not independently verified. |
| Relationship to SCL | **SUPPORTED as a companion quality output from the L2A processing chain; exact per-pixel relationship UNKNOWN.** No source reviewed demonstrates that `CLD_20m` is a remapping of SCL classes. | Do not assume that cloud probabilities can be reconstructed from, or are identical to, SCL classes. |
| Shape / resolution / type | **PASS — metadata says 5490 × 5490, 20 m, `uint8`.** | Exact item asset metadata. `uint8` represents storage values 0–255; this is not evidence that the full numeric interval is a valid probability scale. |
| Semantic value range | **UNKNOWN for this stored COG.** It is described as a probability layer, but the reviewed item and upstream STAC construction code do not give a valid data range, scale, or offset. | Do not assume 0–1, 0–100, or 0–255 as the encoded probability range. |
| Scale / offset | **UNKNOWN / not declared in reviewed asset metadata.** | The `stactools` cloud band construction sets type, resolution, and nodata, but no scale or offset. |
| Nodata metadata | **PASS — the COG/STAC metadata declares 0 as nodata.** The upstream `stactools` implementation explicitly writes `nodata=0` for its cloud asset. | This proves what downstream software is told to treat as nodata; it does not prove that source value 0 was invalid rather than a valid zero-probability observation. |
| Zero's source meaning | **UNKNOWN.** The metadata declaration and sample values do not settle whether zero is intrinsically invalid in the original SAFE layer, or whether the COG conversion/publishing pipeline assigned zero as nodata. | Until resolved, zero/nodata must be treated as unknown, never as “clear sky.” |
| Equivalence to `MSK_CLDPRB` | **UNKNOWN; do not treat as equivalent.** Both names refer to cloud-probability/quality information, but no authoritative mapping, common scale, processing-version guarantee, or same-pixel comparison was established. | The asset is sourced as `qi/CLD_20m.jp2`; naming similarity or common purpose is insufficient to establish equivalence to ESA `MSK_CLDPRB`. |
| Cloud-shadow coverage | **UNKNOWN / not guaranteed.** The asset is titled cloud probabilities, not cloud-and-shadow probabilities. SCL separately provides a cloud-shadow class. | Do not use CLD alone to identify shadows. |
| Consistency over dates/tiles | **Metadata schema is consistent in reviewed stactools fixtures; pixel behavior is UNKNOWN.** Fixtures from multiple dates/products use the cloud asset schema (`uint8`, 20 m, nodata 0). That is not a multi-scene value-coverage or validity study. | No claim is made that every tile/date has non-nodata values, identical source algorithms, or identical cloud-detection performance. |

## Interpretation of the Stage 2E sample

Stage 2E previously sampled 34 small windows (8,704 pixels) from the exact observation. It recorded 8,703 values as declared nodata zeros and one non-nodata value of `1`. The matched center window had 256/256 CLD pixels declared nodata. These are sample-only findings, not new Stage 2F measurements and not a scene-wide coverage estimate.

The sample is compatible with a largely unavailable/zero-filled cloud layer in the sampled windows, but cannot distinguish source nodata from a valid encoded probability of zero. It therefore neither validates nor disproves the cloud-probability interpretation.

## Decision for use

**FAIL for operational cloud masking at present; UNKNOWN scientific value scale and zero semantics.** Preserve the layer and metadata, but do not threshold it, interpret zeros as clear, or substitute it for `MSK_CLDPRB` until the producer semantics and encoding are independently established. A safe future validation would need authoritative source-format documentation or a traceable producer specification, and controlled comparison against a verified quality source. Stage 2F did not perform that validation.

## Source references

- [Exact Bastar Earth Search item](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a/items/S2B_T44QNG_20210224T050117_L2A)
- [Element84 C1 collection documentation](https://raw.githubusercontent.com/Element84/earth-search/main/docs/collections/sentinel-2-l2a.md)
- [`stactools` Sentinel-2 constants](https://github.com/stactools-packages/sentinel2/blob/main/src/stactools/sentinel2/constants.py)
- [`stactools` STAC asset construction](https://github.com/stactools-packages/sentinel2/blob/main/src/stactools/sentinel2/stac.py)
- [Copernicus Sentinel-2 processing](https://sentiwiki.copernicus.eu/web/s2-processing)
- [Copernicus Sentinel-2 product description](https://sentiwiki.copernicus.eu/web/s2-products)
