# CLD_20m Semantics and Raster Alignment

Observation: `S2B_T44QNG_20210224T050117_L2A`  
Source product: `S2B_MSIL2A_20210224T045759_N0500_R119_T44QNG_20230603T034756.SAFE`

## CLD_20m findings

| Question | Result | Evidence |
|---|---|---|
| Is zero declared nodata in the COG? | **PASS** | Stage 2D raster metadata and the Stage 2E reads report `nodata=0`. |
| Is that declaration semantically correct for the original source data? | **UNKNOWN** | The COG metadata declares zero nodata, but inspected C1 item metadata does not explain whether zero represents missing data or a valid zero cloud probability in the source. No source-product pixel comparison was performed. |
| Were valid values found outside the Stage 2D center sample? | **PASS, sampled locations only** | Across 34 distributed windows, one of 8,704 cells was non-nodata and had stored value 1, in `col=3550,row=256,width=16,height=16`. |
| Does value 1 have a verified probability scale or interpretation? | **UNKNOWN** | The provider calls the asset “Cloud Probabilities” and identifies it as `uint8` at 20 m, but no scale, offset, valid range, threshold meaning, or generation method was established. |
| Is CLD_20m equivalent to ESA `MSK_CLDPRB`? | **UNKNOWN** | The asset is named `CLD_20m`, not `MSK_CLDPRB`; the inspected item/collection metadata does not document equivalence, and no same-pixel comparison with the original ESA layer was made. |
| Can CLD_20m produce a defensible clear-pixel mask now? | **UNKNOWN / not demonstrated** | 8,703/8,704 sampled cells are declared nodata. The lone non-nodata value cannot be interpreted as a cloud probability from available documentation. Do not treat zero or nodata as clear. |

The Stage 2D center sample was in a nodata area. The Stage 2E distributed sample found one non-nodata value elsewhere, but does not show whether usable data exist throughout the scene. The sample distribution is not an estimate of scene-wide coverage.

## SCL interpretation

SCL is a separate, standard Level-2A categorical layer and is independently usable as a first-pass cloud/shadow exclusion source when its processing-baseline class definitions are respected. It is not ground truth and may contain classification errors.

For this exact N0500 / processing baseline 05.00 product, class 2 is not assumed to have the newer “cast shadows” interpretation. It is treated conservatively as a dark-feature/ambiguous category unless baseline-specific documentation confirms otherwise. The center sample contains no class 2 pixels. The sampled center SCL values are:

| Code | Interpretation for this sample | Count |
|---:|---|---:|
| 4 | Vegetation | 2 |
| 5 | Not vegetated | 254 |

No values for no-data, saturated/defective, dark-feature, cloud-shadow, unclassified, cloud, cirrus, water, or snow/ice classes occurred in the center window. For future screening, exclude SCL 0 and 1 as invalid; classes 3, 8, 9, and 10 as cloud/shadow/cirrus; class 7 as uncertain; class 11 from clear forest imagery as snow/ice; and treat class 2 conservatively until the exact PB05.00 interpretation is verified. Water class 6 is cloud-free but remains a non-forest target class, not an invalid observation by itself.

The official Copernicus processing reference describes the SCL algorithm and class labels, including the later class-2 terminology: https://sentiwiki.copernicus.eu/web/s2-processing. Because the current online table reflects newer processing documentation, the product baseline must be considered when interpreting historical class 2.

## Alignment findings

| Asset group | Dimensions | Pixel size | CRS | GDAL transform |
|---|---:|---:|---|---|
| B02/B03/B04/B08 | 10,980 × 10,980 | 10 m | EPSG:32644 | `(499980, 10, 0, 2200020, 0, -10)` |
| SCL / CLD_20m | 5,490 × 5,490 | 20 m | EPSG:32644 | `(499980, 20, 0, 2200020, 0, -20)` |

**Spatial alignment: PASS.** All six COGs share the same upper-left origin and corresponding extent; the 20 m grid is aligned to the 10 m grid at a 2:1 pixel ratio. The center reads cover the same ground footprint. This confirms geometric alignment, not valid-data completeness: CLD_20m is nodata for all 256 center QA pixels, so the center's all-six-layer common valid count is 0.

## Transfer evidence and limits

- CLD_20m: 38,137 bytes across 276 requests for 34 small windows; all completed responses were HTTP 206 with matching ranges and lengths.
- SCL center window: 37,947 bytes across 121 requests; all completed responses were HTTP 206 with matching ranges and lengths. The conservative per-asset cap for this read was 1 MiB.
- B02 paired-window attempt: stopped at the per-asset 5 MiB guard. Exact received bytes were not emitted by the runner, so the byte total and attempted-window statistics are **UNKNOWN**. No follow-up B02 requests were made.
- No complete asset was retrieved or persisted. The B02 attempt was capped far below its 209,824,302-byte object size.

## Documentation examined

- Earth Search C1 Bastar item: https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a/items/S2B_T44QNG_20210224T050117_L2A
- Earth Search C1 collection: https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a
- Copernicus Sentinel-2 processing: https://sentiwiki.copernicus.eu/web/s2-processing
- Copernicus Sentinel-2 product structure: https://sentiwiki.copernicus.eu/web/s2-products
