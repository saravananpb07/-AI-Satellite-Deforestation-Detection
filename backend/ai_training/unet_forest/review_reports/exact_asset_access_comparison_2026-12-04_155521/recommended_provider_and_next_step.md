# Recommended Provider and Next Step

## Recommendation

Use the two Earth Search Collection 1 items in `sentinel-2-c1-l2a`, backed by `e84-earth-search-sentinel-data`, as the first candidate for a future bounded validation:

- Bastar item: `S2B_T44QNG_20210224T050117_L2A`
- Eastern Arunachal item: `S2A_T46RCQ_20210101T043436_L2A`

Both C1 `s2:product_uri` values exactly equal the selected N0500 SAFE product names. Each exact item exposes:

1. B02, B03, B04 and B08 10 m COGs.
2. SCL at 20 m.
3. A same-item 20 m `cloud` asset at `CLD_20m.tif`.

The assets are HTTPS URLs; the item reports `storage:requester_pays=false`, and the AWS Open Data Registry lists the E84 bucket as non-requester-pays. This avoids Copernicus account authentication, Microsoft SAS signing, and the requester-pays ZIP archive bucket. No new account or credentials are indicated by the public-access metadata.

The C1 `cloud` asset is called “Cloud Probabilities,” not `MSK_CLDPRB`. It is a same-item alternative, but its source algorithm, thresholds, mask semantics, and pixel equivalence to ESA `MSK_CLDPRB` remain unverified. If strict use of original `MSK_CLDPRB` is mandatory, do not treat C1 as satisfying that exact requirement without separately establishing provenance and content.

## What this does and does not establish

- **Established from metadata:** exact N0500 product association; matching platform/tile; asset URLs and advertised band names, grids, data types, nodata and sizes; availability of SCL and same-item cloud-probability COGs; C1 bucket is advertised as non-requester-pays.
- **Not established:** successful GET of any raster object; actual COG decoding; checksums against bytes; pixel values; cloud probability semantics; exact agreement with ESA's original quality layer; AOI-level valid-pixel percentage; or patch yield.
- Anonymous exact-prefix S3 object listings returned expected C1 object names and metadata. This is not a test of retrieving the raster bytes.

AWS Open Data does not charge a requester-pays fee for this bucket according to current registry metadata, but unrelated network, compute or egress charges can depend on the route used. Check current provider terms before large transfers. Sentinel data use remains subject to ESA's data notice.

## Smallest safe next step (only after approval)

Perform a narrowly bounded read/validation of one representative window per region from the six C1 assets (B02/B03/B04/B08/SCL/CLD_20m), not full scenes. Before that read:

1. Confirm the chosen small AOI/window and maximum bytes with the user.
2. Use only the item asset URLs above; never fall back to a full SAFE ZIP.
3. Record HTTP status, returned byte count and available object checksum/ETag metadata without logging secrets (none are expected for the public URLs).
4. Validate data decoding, CRS, transforms, dimensions, nodata, pixel size, common overlap and band alignment.
5. Inspect C1's cloud values and SCL legend/source documentation before defining a cloud threshold. Keep the two regions and acquisitions separate.

No acquisition, raster read, project edit, dataset creation, model operation, or cost-incurring service was initiated in this investigation. Wait for explicit approval before any asset-byte request.
