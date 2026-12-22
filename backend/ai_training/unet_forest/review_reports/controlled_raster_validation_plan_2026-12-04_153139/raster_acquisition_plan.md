# Controlled Exact-Product Raster Acquisition Plan

Assessment: 2026-12-04  
Status: **PLANNING ONLY — no imagery was downloaded**

## Exact products and assets

Use the OData UUIDs previously verified:

| Region | Product UUID | SAFE product | Tile/granule |
|---|---|---|---|
| Bastar | `bb18b403-2035-4a26-b56d-0f99661c33a3` | `S2B_MSIL2A_20210224T045759_N0500_R119_T44QNG_20230603T034756.SAFE` | 44QNG / `L2A_T44QNG_A020737_20210224T050117` |
| Eastern Arunachal | `5a0f7f01-f956-429d-b83a-c78774cf22f1` | `S2A_MSIL2A_20210101T043151_N0500_R133_T46RCQ_20230224T084621.SAFE` | 46RCQ / `L2A_T46RCQ_A028873_20210101T043436` |

For each exact product, the proposed minimum set is six files: B04, B03, B02 and B08 from `IMG_DATA/R10m`; SCL from `IMG_DATA/R20m`; and `MSK_CLDPRB_20m.jp2` from `QI_DATA`. All paths are relative to the named SAFE product and its single listed granule. The `MSK_CLDPRB_60m` alternative, optional snow/classification masks, all other bands, and full SAFE archives are excluded from this small validation.

The manifest records OData `ContentLength` values, not downloaded-file sizes. Metadata inventory is not proof that the provider will authorize or complete a raster transfer.

## Bounded retrieval method (only after approval)

Use the OData product UUID and exact nested Nodes path to request each listed file individually (the asset node's value), not the SAFE product `$value` archive endpoint. Limit the request to these 12 listed assets across the two products. Record product UUID, SAFE name, relative path, byte count, HTTP result and local SHA-256 for each acquired file. Do not follow a fallback that downloads an entire SAFE product; stop and ask for approval if selective asset retrieval is unsupported or blocked.

Stage any later approved files in a new, isolated directory under the U-Net workspace. Do not put files in, overwrite, or move the existing `source_data` or dataset directories. No staging directory was created during this planning step.

## Scope and coverage caveat

One product per candidate is one MGRS tile, not the full candidate AOI. These representative products intersect their AOIs but do not alone cover the complete Bastar or Eastern Arunachal AOI. The test should calculate valid-pixel fraction only within the intersection of the chosen tile footprint and AOI. It must not present that result as a full-AOI region statistic. Full-AOI coverage would need the other six/nine same-date tile products and a separately approved expansion of scope.

## Validation gates

After an approved retrieval, validate file identity and readability first; then inspect raster CRS, data type, dimensions, geotransform, pixel size, nodata and masks. Confirm all four 10 m bands share an identical grid. Verify that SCL and cloud probability have expected 20 m grids, overlap the spectral rasters, and belong to the same exact product/granule. Use nearest-neighbor resampling to transfer 20 m QA cells onto the 10 m grid; keep the effective QA resolution documented as 20 m.

No geospatial or model package will be installed. If available existing tools cannot inspect these assets, stop and request approval before changing dependencies.

See [raster_validation_workflow.md](./raster_validation_workflow.md), [storage_estimation.json](./storage_estimation.json), and [exact_product_asset_manifest.csv](./exact_product_asset_manifest.csv) for the detailed plan and inputs.
