# Final Recommendation

## Decision

**Exact-product validation is technically reproducible using Copernicus Data Space OData product UUIDs, followed by local processing of assets from that exact SAFE.** Metadata-only checks verified the required spectral and quality file inventory for one representative product in each candidate region.

**Sentinel Hub Process API alone is not an exact-product route.** Its time/mosaicking-based selection does not provide a documented OData UUID pin, so the earlier time-filtered clear-pixel figures remain time-window observations, not verified per-product statistics.

## Region assessment

| Criterion | Bastar | Eastern Arunachal |
|---|---|---|
| UUID-specific OData product identity | Verified for inspected representative product | Verified for inspected representative product |
| B04/B03/B02/B08 at nominal 10 m | Verified in SAFE R10m inventory | Verified in SAFE R10m inventory |
| Same-product SCL and cloud-probability asset | SCL 20 m and `MSK_CLDPRB_20m`/`60m` listed | SCL 20 m and `MSK_CLDPRB_20m`/`60m` listed |
| Exact-product 10 m clear-pixel statistics | Not computed | Not computed |
| 2021 catalogue groups / complete expected tile groups | 73 / 73 (six expected tiles per group) | 146 / 73 (nine expected tiles per group) |
| Complete groups with every tile cloud metadata <=20% | 20 | 5 |
| Prior single-date 100 m combined-clear estimate | 98.132969% (2021-02-24; time-filtered, not exact-product-pinned) | 80.327243% (2021-01-01; time-filtered, not exact-product-pinned) |
| Independent of existing train/validation geography | Prior split-footprint review found candidate region geographically separate | Prior split-footprint review found candidate region geographically separate |

Bastar remains the **provisional lead** based on prior limited evidence. Its selected tile footprint alone is not the whole AOI; prior selected-scene footprint unions across all tiles reached 100% for both candidate groups. The earlier single-date clear percentages came from time-filtered requests, not exact product UUIDs. Catalogue groups and cloud-cover metadata are not pixel-quality measurements. This investigation does not establish that Bastar is superior over the full year: only one representative product per region had its SAFE assets inventoried, and neither region has exact-product pixel statistics or valid-patch counts.

## Next safe step

If approved, perform a bounded acquisition of selected exact SAFE assets (or product archives if selective OData retrieval is not practical), then validate their raster metadata and calculate local AOI-level quality statistics from the same-product SCL and cloud-probability layers. Keep the product UUID, SAFE name, tile, baseline, asset paths, resampling, and mask rules in the resulting provenance record. No further Process API time-filtered statistics should be represented as exact-product results.

No imagery, WorldCover rasters, datasets, or patches were downloaded or created. No model, application, normalization, credentials, or configuration was changed. No training, inference, or GPU work was performed.
