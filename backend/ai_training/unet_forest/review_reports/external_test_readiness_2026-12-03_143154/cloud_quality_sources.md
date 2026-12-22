# Cloud-quality source investigation

Review date: 2026-12-03

## Local findings

The local source inventory contains:

- `backend/ai_training/source_data/sentinel2_rgbnir_2020_N11E076.tif`
- `backend/ai_training/source_data/sentinel2_rgbnir_2021_N11E076.tif`
- `backend/ai_training/source_data/worldcover_2020_N09E075.tif`
- `backend/ai_training/source_data/worldcover_2021_N09E075.tif`
- `backend/ai_training/source_data/hansen_lossyear_20N070E.tif`

The Sentinel-2 TIFFs are four-band `uint16` annual median L2A composites, with `B04, B03, B02, B08` order, `0.0001` scale, EPSG:4326, a 12000 x 12000 grid, and nominal 10 m product resolution. The 2021 composite records product and algorithm version V2.0.0 and year bounds. Its tags do not identify contributing scene IDs or a per-observation quality process. No local SCL, QA60, s2cloudless, Cloud Score+, cloud/shadow mask, or per-observation provenance raster was found.

`training_config.json` explicitly says cloud quality is unavailable and that validity is nodata-only. `hansen_lossyear_20N070E.tif` is forest-loss-year data, not a cloud-quality source. The cloud-coverage placeholder in `backend/app/services/preprocessing_service.py` is not a pixel-aligned cloud mask.

## Scientifically suitable options

| Source | Useful information | Native grid | Limitations and use |
|---|---|---:|---|
| Sentinel-2 L2A SCL | Per-scene classification. Mask no-data (0), defective/saturated (1), cloud shadow (3), cloud classes (8, 9), cirrus (10), and snow/ice (11). Treat class 7 (low-probability cloud/unclassified) conservatively. Class 2 is dark-area pixels, not a definitive shadow label; consider excluding only after inspection. | 20 m | Preferred scene-level categorical QA. Resample only with nearest-neighbor and apply before compositing. |
| Sentinel-2 QA60 | Bit 10 opaque cloud and bit 11 cirrus flags. | 60 m | Coarse and does not provide a dedicated shadow mask. A supplementary check, not a substitute for SCL or a validated shadow mask. Earth Engine documents a QA60 polygon-mask gap from 2022-01-25 to 2024-02-28; the 2021 period predates that gap. |
| Sentinel-2 Cloud Probability (s2cloudless) | `probability` from 0 to 100 for cloud likelihood. Link to the corresponding Sentinel-2 scene by `system:index`; a scene-matched join is required. | 10 m | Select a threshold using documented QA review; no threshold is approved here. Derive shadow candidates separately, for example from cloud projection plus dark NIR pixels, or use SCL class 3. |
| Google Cloud Score+ | `cs` and `cs_cdf`, continuous clear-pixel quality scores from 0 to 1; scene IDs / `system:index` allow matching. | 10 m | Useful alternate or complementary QA. The catalog notes archive backfill is ongoing, so confirm coverage for every scene. Its example threshold is illustrative only and is not adopted here. |

Cloud and shadow exclusions must be applied to each source observation before calculating a median composite. A mask of the final composite cannot be reconstructed from nodata alone. Do not treat annual median compositing as evidence that clouds were removed.

### Compatibility with the existing composite

The local 2021 raster supplies an annual median image but not the scene list, per-scene QA, or an output-aligned count/quality mask. Consequently, available public SCL or probability assets cannot yet be joined to the exact observations that contributed to this composite. A separately built 2021 clear-sky composite would have different provenance and possibly different radiometry; it must not be presented as a mask for the existing TIFF.

To resolve the training-data cloud gap, obtain either:

1. the original composite's scene manifest and matching per-observation QA, together with the original compositing rules; or
2. an official clear-observation/quality mask produced for the exact existing composite and aligned to its transform.

If neither exists, cloud handling for the existing training dataset remains blocked. A new independently sourced test composite can be cloud-masked, but it does not retroactively fix training data.

## Recommended acquisition workflow

1. Resolve exact candidate footprint and 2021 acquisition interval (`2021-01-01` inclusive to `2022-01-01` exclusive).
2. Obtain Sentinel-2 L2A B04/B03/B02/B08 plus same-scene SCL, scene IDs, sensing times, product IDs, processing baselines, and scale/offset metadata. Alternatively, obtain scene-linked s2cloudless or Cloud Score+ and retain its product/model version.
3. Check one-to-one scene/QA matches and inspect mask coverage. Do not infer clear pixels from nodata or RGB appearance.
4. Apply cloud, cirrus, shadow, defective-pixel, and nodata exclusions per observation. Resample categorical QA with nearest-neighbor only; keep the chosen probability/quality threshold explicit and reviewable.
5. Composite the valid observations and write a separate cloud-validity mask, observation-count layer, and provenance manifest. Preserve excluded pixels as invalid; do not turn missing QA into clear.
6. Align the reflectance, quality, WorldCover, and binary class-10 mask to one recorded transform. Keep the cloud-valid mask separate from the forest target mask.

## Official documentation

- [Sentinel-2 SR Harmonized catalog](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED) - band scales, SCL, QA60 and resolution.
- [Sentinel-2 Cloud Probability catalog](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_CLOUD_PROBABILITY) - probability band and matching details.
- [Cloud Score+ S2 Harmonized catalog](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_CLOUD_SCORE_PLUS_V1_S2_HARMONIZED) - QA bands, source IDs, availability and terms.
- [s2cloudless cloud/shadow tutorial](https://developers.google.com/earth-engine/tutorials/community/sentinel-2-s2cloudless) - scene joining, cloud probability and projected-shadow approach. This is a community tutorial, not product documentation.
- [Copernicus Data Space OData API](https://documentation.dataspace.copernicus.eu/APIs/OData.html) - catalog/product discovery.
- [Copernicus Data Space token documentation](https://documentation.dataspace.copernicus.eu/APIs/Token.html) - product download authentication.

No datasets or credentials were accessed or downloaded for this review.
