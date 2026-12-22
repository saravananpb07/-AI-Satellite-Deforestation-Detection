# Exact Sentinel-2 Product Retrieval Investigation

Assessment: 2026-12-04  
Scope: metadata-only OData inspection; no product archive or raster content was downloaded.

## Result

An exact-product route is technically available through Copernicus Data Space OData: product UUIDs identify SAFE products, and the OData `Nodes` hierarchy exposes their contents. The sample products' metadata listings contain the four required 10 m bands plus product-associated 20 m SCL and cloud-probability (`MSK_CLDPRB_20m`) assets. These listings establish asset presence and association to the requested product; they do not establish pixel values, clear-pixel percentages, or mask accuracy.

The route is distinct from Sentinel Hub Process API selection. Process API requests select Sentinel-2 L2A data using collection/time/filter/mosaicking semantics; the documented interface does not provide an OData product UUID pin. A narrow time window is not an exact-product guarantee. Thus exact-product validation should retrieve the specific SAFE by UUID and calculate quality metrics locally from assets within that SAFE.

## Representative products inspected

| Candidate | OData product UUID | Product name | Acquisition | Platform / relative orbit / tile | Baseline |
|---|---|---|---|---|---|
| Bastar | `bb18b403-2035-4a26-b56d-0f99661c33a3` | `S2B_MSIL2A_20210224T045759_N0500_R119_T44QNG_20230603T034756.SAFE` | 2021-02-24 04:57:59.024 UTC | S2B / 119 / 44QNG | N0500 |
| Eastern Arunachal | `5a0f7f01-f956-429d-b83a-c78774cf22f1` | `S2A_MSIL2A_20210101T043151_N0500_R133_T46RCQ_20230224T084621.SAFE` | 2021-01-01 04:31:51.024 UTC | S2A / 133 / 46RCQ | N0500 |

These identity fields agree with the existing selected-scene manifest. OData returned one `GRANULE` folder for each inspected tile; the granule identifiers were `L2A_T44QNG_A020737_20210224T050117` and `L2A_T46RCQ_A028873_20210101T043436`.

The OData `GeoFootprint` property returned a polygon for each exact product:

- Bastar tile 44QNG, EPSG:4326, lon/lat vertices: `(80.999808930,19.896427130)`, `(80.999810085,18.904132687)`, `(82.042382063,18.901208843)`, `(82.048719635,19.893337529)`, and back to the first point.
- Eastern Arunachal tile 46RCQ, EPSG:4326, lon/lat vertices: `(90.982494345,27.107979524)`, `(90.999813648,26.117197498)`, `(92.097741009,26.128253423)`, `(92.089923364,27.119521226)`, and back to the first point.

These are individual tile-product footprints, not the full AOI. Prior manifest rows report 100% coverage for the **union of all six Bastar tiles** and **all nine Eastern Arunachal tiles** in the respective selected acquisition group. Do not infer full candidate-AOI coverage from either representative tile alone.

## Asset inventory findings

For each inspected product, metadata-only listings exposed:

- `IMG_DATA/R10m`: `B02_10m.jp2`, `B03_10m.jp2`, `B04_10m.jp2`, and `B08_10m.jp2`.
- `IMG_DATA/R20m`: `SCL_20m.jp2`.
- `QI_DATA`: `MSK_CLDPRB_20m.jp2` and `MSK_CLDPRB_60m.jp2`.

The matching product and granule path prefixes bind these assets to the same SAFE identity; no separate acquisition was substituted. Bastar's listing also exposed `MSK_SNWPRB_20m.jp2` and `MSK_CLASSI_B00.jp2`; Eastern Arunachal's listing exposed `MSK_SNWPRB_20m.jp2`. These are presence checks only. `CLD` is not listed as a standalone asset; the SAFE's `MSK_CLDPRB` filename indicates a Sen2Cor cloud-probability asset. The inspected inventories do not show `CLM` or `CLP` assets; those names refer to Sentinel Hub-provided layers in its service context and must not be treated as exact SAFE assets based on this evidence. A complete, semantically validated data-validity mask and the nodata behavior have not been established from filenames alone.

## Reproducible validation approach

1. Select the catalogue product UUID and record the SAFE name, tile, acquisition time, baseline, and footprint from OData metadata.
2. In a separately approved acquisition phase, retrieve only the required assets from that UUID's SAFE (or the exact SAFE archive if selective retrieval is not practical), retaining the UUID and source paths in a manifest.
3. Use B04/B03/B02/B08 on their native 10 m grid. Use same-product SCL and `MSK_CLDPRB_20m`; resample categorical SCL with nearest-neighbor and document that its effective class detail remains 20 m. Define cloud and shadow exclusions explicitly (including SCL cloud-shadow/cloud/cirrus classes) and treat cloud-probability thresholds as a policy, not ground truth.
4. Derive and record data validity from raster nodata and applicable quality masks; inspect `MSK_QUALIT`/`MSK_DETFOO` semantics rather than assuming these detector/quality masks equal a complete valid-data mask. Verify CRS, transform, dimensions, and alignment from retrieved raster metadata. Do not infer these from filenames alone.
5. Compute AOI clear-pixel statistics locally on the aligned grid. Preserve the exact product UUID, asset names, resampling, mask classes/thresholds, and processing version.

The SAFE layer inventory gives a reproducible provenance chain, but actual grid alignment, nodata semantics, class distributions, AOI-level clear coverage, and geographic patch yield remain unverified until authorized raster-level processing.

## Other official Copernicus access interfaces

The official CDSE OData route was verified for UUID-keyed product metadata and Nodes asset inventory, and its documented product `$value` route is the direct exact-product archive route. The CDSE STAC catalogue can provide item/asset discovery, but an exact UUID-to-download path was not independently tested here; it should be treated as an alternative discovery interface, not as evidence that the Process API is UUID-pinned. CDSE S3 access is another possible exact-object route, but its credential/entitlement requirements were not tested or configured. OData remains the simplest demonstrated route for these products.

## Annual catalogue context

The existing 2021 manifest contains 73 Bastar acquisition/orbit groups, each with the expected six tile records, and 146 Eastern Arunachal groups, of which 73 have the expected nine tile records. The prior catalogue summary identified 20 Bastar complete groups and 5 Eastern Arunachal complete groups where every tile's metadata cloud cover was at most 20%. These are catalogue indicators only; they are not exact-product pixel cloud statistics or annual usable-observation counts.

## Sources

- Copernicus Data Space OData API: <https://documentation.dataspace.copernicus.eu/APIs/OData.html>
- Exact Bastar product metadata and GeoFootprint: <https://catalogue.dataspace.copernicus.eu/odata/v1/Products(bb18b403-2035-4a26-b56d-0f99661c33a3)?$select=Id,Name,ContentDate,GeoFootprint>
- Exact Eastern Arunachal product metadata and GeoFootprint: <https://catalogue.dataspace.copernicus.eu/odata/v1/Products(5a0f7f01-f956-429d-b83a-c78774cf22f1)?$select=Id,Name,ContentDate,GeoFootprint>
- OData product content metadata queried for the Bastar UUID: <https://download.dataspace.copernicus.eu/odata/v1/Products(bb18b403-2035-4a26-b56d-0f99661c33a3)/Nodes(S2B_MSIL2A_20210224T045759_N0500_R119_T44QNG_20230603T034756.SAFE)/Nodes>
- OData product content metadata queried for the Eastern Arunachal UUID: <https://download.dataspace.copernicus.eu/odata/v1/Products(5a0f7f01-f956-429d-b83a-c78774cf22f1)/Nodes(S2A_MSIL2A_20210101T043151_N0500_R133_T46RCQ_20230224T084621.SAFE)/Nodes>
- Sentinel Hub Process API: <https://docs.sentinel-hub.com/api/latest/api/process/>
- Sentinel Hub Sentinel-2 L2A collection reference: <https://docs.sentinel-hub.com/api/latest/data/sentinel-2-l2a/>

No credentials were read or exposed. No imagery, labels, or model outputs were downloaded or generated.
