# API Selection Limitations

## Exact product versus time-based mosaicking

The existing Sentinel Hub integration and the documented Process API request semantics select Sentinel-2 L2A data by collection, time interval, filters, and mosaicking behavior. No documented Process API field was found that pins an OData product UUID. A narrow acquisition-time interval can still include multiple tile products, reprocessed versions, or mosaicked inputs. Process API `input.data[].id` is a request-local alias, not a product identifier. Its response is not a sufficient exact-product provenance record.

The Statistical API does not resolve that limitation: the prior request/response inspection found no UUID selector and no source-product UUID in the returned statistics. Do not issue further time-filtered statistics and label them as exact-product statistics.

## What OData establishes

OData product UUIDs uniquely address product resources. For each of the two representative products, the OData Nodes metadata hierarchy resolved the UUID to the expected SAFE name and exposed its granule assets. It verified that the required bands and quality file names coexist under the same SAFE/granule path.

The documented UUID-specific `$value` route retrieves the exact product archive, but it is a product download, not a metadata/statistics-only operation. No archive or individual raster object was downloaded in this assessment. OData Nodes metadata proves file inventory and product association, not the contents/pixel values of those files.

## Quality and grid limitations

- Same-product SCL is present at nominal 20 m; same-product `MSK_CLDPRB_20m` and `MSK_CLDPRB_60m` are present in QI_DATA. This is stronger product-level matching evidence than a separately selected Process API layer.
- `CLM` and `CLP` were not verified as SAFE assets in the inspected listings. Do not conflate these service layer names with SAFE's `MSK_CLDPRB`.
- A 10 m output mask can be formed by nearest-neighbor expansion of categorical SCL and explicit resampling of probability data, but this does not add native 10 m QA detail. The chosen cloud-probability threshold and SCL classes need an explicit, versioned policy.
- Filenames and folders identify nominal resolutions, not full geospatial alignment. CRS, affine transform, dimensions, nodata, and co-registration must be checked from raster metadata before statistics. No cloud-free proportion or valid-patch yield is available from the metadata listings.
- Archive access with the existing client-credentials configuration has not been tested in this phase. Do not assume download authorization or account entitlements without a separately approved access test.

## Safe conclusion

For reproducible exact-product validation, use the catalogue UUID to retrieve the corresponding SAFE assets and compute the AOI statistics locally, preserving a provenance manifest. This requires explicit approval for the later raster acquisition/processing phase. Until then, the method is technically specified but no image-based quality result has been produced.
