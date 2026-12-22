# SCL classes and conservative cloud masking

## Source and resolution

For the Bastar observation, SCL is the ESA/Copernicus Level-2A scene-classification layer, represented by Earth Search as a categorical `uint8` asset at 20 m. Its classes are categorical labels, not continuous scores. The Stage 2D evidence found the SCL grid geometrically aligned with the four 10 m reflectance bands, but the spatial resolution differs.

The published `stactools` SCL mapping identifies class 0 as no data, class 1 as saturated/defective, class 2 as dark-area pixels with a historical dark-features/shadows description, class 3 as cloud shadows, classes 4–6 as vegetation / not-vegetated / water, class 7 as unclassified, classes 8–9 as medium/high-probability cloud, class 10 as thin cirrus, and class 11 as snow/ice. Copernicus' current class documentation may label class 2 as cast shadows; the exact Bastar product is processing baseline `05.00`, and its item exposes separate `s2:dark_features_percentage` and `s2:cloud_shadow_percentage` properties. Therefore class 2 must be treated as a version-sensitive dark/ambiguous category, not silently equated with only cloud shadow or accepted as clear.

## Conservative interpretation

| SCL code | Published meaning relevant to this product | Recommended treatment for clear-image eligibility |
|---:|---|---|
| 0 | No data | Invalid; exclude. |
| 1 | Saturated or defective | Invalid/quality defect; exclude. |
| 2 | Dark area / historically “dark features/shadows”; version-sensitive | Ambiguous; exclude from clear eligibility or mark ignore. Do not automatically call it cloud shadow. |
| 3 | Cloud shadow | Exclude. |
| 4 | Vegetation | Clear candidate, subject to all other validity checks. |
| 5 | Not vegetated | Clear candidate, subject to all other validity checks. This is not a forest ground-truth label. |
| 6 | Water | Clear candidate for image quality; it may be a valid non-tree/background target if the target-label policy includes water. |
| 7 | Unclassified | Unknown class; exclude or mark ignore, not clear. |
| 8 | Cloud, medium probability | Exclude. |
| 9 | Cloud, high probability | Exclude. |
| 10 | Thin cirrus | Exclude. |
| 11 | Snow or ice | Exclude for this tropical forest analysis; this is not a cloud label but can invalidate the intended surface observation. |

**Conservative initial invalid/ignore set:** `{0, 1, 2, 3, 7, 8, 9, 10, 11}`. Classes `{4, 5, 6}` are only *clear candidates*, not a claim that the pixel is cloud-free or suitable for a particular label. If class 6 is included in a binary tree-cover task, it should ordinarily be a non-tree class rather than a cloud exclusion.

## Spatial alignment and resampling

- Do not interpolate SCL values with bilinear/cubic resampling. Use nearest-neighbour when a categorical grid must be mapped to another grid.
- Because SCL is 20 m and B02/B03/B04/B08 are 10 m, nearest-neighbour upsampling repeats a 20 m class over a 2 × 2 block of 10 m pixels. This does not create 10 m cloud-boundary information; mixed pixels and geolocation differences remain possible.
- An alternative is to retain a 20 m analysis grid, or derive a conservative 10 m validity mask where any contributing 20 m SCL cell is invalid. The choice should be fixed before dataset preparation and used consistently.
- Confirm exact transforms, extents, nodata, and overlap for the full selected AOI before claiming alignment. Stage 2D demonstrated alignment for the inspected observation/assets; it did not establish scene-wide valid overlap.

## Scientifically defensible use and limitations

SCL-only masking is defensible as a **conservative first-pass exclusion/ignore mask** when cloud probability is unavailable or unverified. It is not ground truth and cannot certify a cloud-free dataset. Scene classification can omit or misclassify thin clouds, cloud edges, shadows, dark surfaces, and mixed 20 m pixels. Do not count SCL class 5 (“not vegetated”) as evidence of poor imagery or as a substitute for ESA WorldCover labels.

Use the SCL cloud/shadow/cirrus classes directly and keep dark/ambiguous class 2 and unclassified class 7 out of the clear set. An additional spatial buffer around cloud/shadow regions can reduce edge contamination, but should not be added blindly: Copernicus documentation describes dilation in relevant Sen2Cor processing versions, and the exact processor settings and existing product dilation for this item were not verified in Stage 2F. Any additional buffer should be justified against the product processor, 20 m mask resolution, alignment uncertainty, and intended evaluation tolerance.

## Evidence sources

- [Exact Bastar item metadata](https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a/items/S2B_T44QNG_20210224T050117_L2A), including processing baseline and class-summary fields.
- [`stactools` SCL class mapping](https://github.com/stactools-packages/sentinel2/blob/main/src/stactools/sentinel2/stac.py).
- [Copernicus Sentinel-2 processing documentation](https://sentiwiki.copernicus.eu/web/s2-processing).
- [Copernicus Sentinel-2 L2A product description](https://sentiwiki.copernicus.eu/web/s2-products).
- Prior project evidence: `review_reports\stage2d_access_validation_2026-12-04_160703\` and `review_reports\stage2e_cloud_validation_2026-12-04_162440\`.
