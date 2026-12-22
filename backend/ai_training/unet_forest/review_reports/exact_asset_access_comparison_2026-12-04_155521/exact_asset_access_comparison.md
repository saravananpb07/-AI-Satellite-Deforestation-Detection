# Exact Sentinel-2 Public Asset Access Comparison

Investigation date: 2026-12-04  
Scope: metadata-only comparison for the two specified Sentinel-2 observations. No raster objects, asset bytes, HTTP Range requests, credentials, or SAS tokens were accessed or generated.

## Executive result

**Recommended source for a future, explicitly approved bounded validation:** Earth Search Collection 1 (`sentinel-2-c1-l2a`) COG assets in `e84-earth-search-sentinel-data`.

Both C1 STAC items map to the exact requested N05.00 SAFE products by `s2:product_uri`, not merely by date or tile. Each advertises B02/B03/B04/B08 COGs at 10 m, SCL at 20 m, and a same-item 20 m `CLD_20m.tif` cloud-probability asset. The item reports `storage:requester_pays=false`; its asset URLs are HTTPS. The AWS Open Data Registry likewise marks the E84 bucket non-requester-pays. This is the strongest metadata-supported combination of exact-source identity, spectral bands, and matching cloud QA.

This establishes **metadata-level feasibility**, not successful raster retrieval or JP2/COG decoding. No asset GET/HEAD was attempted. The C1 cloud asset is advertised as “Cloud Probabilities”; it is not named `MSK_CLDPRB`, and its pixel-level equivalence to the original SAFE quality layer has not been tested.

## Exact item identity

| Region | Requested SAFE product | Earth Search C1 item | C1 metadata match |
|---|---|---|---|
| Bastar | `S2B_MSIL2A_20210224T045759_N0500_R119_T44QNG_20230603T034756.SAFE` | `S2B_T44QNG_20210224T050117_L2A` | `s2:product_uri` equals requested SAFE name; tile `44QNG`; baseline `05.00`; platform Sentinel-2B |
| Eastern Arunachal | `S2A_MSIL2A_20210101T043151_N0500_R133_T46RCQ_20230224T084621.SAFE` | `S2A_T46RCQ_20210101T043436_L2A` | `s2:product_uri` equals requested SAFE name; tile `46RCQ`; baseline `05.00`; platform Sentinel-2A |

The C1 item IDs differ from the legacy Earth Search IDs, but `s2:product_uri`, tile, platform and processing baseline establish that the C1 entries point to the requested products. The C1 item properties report `processing:software.sentinel-2-c1-l2a-to-stac=v2023.12.01`; this identifies the COG/STAC conversion workflow, not a different Sentinel acquisition.

## Per-source findings

### Earth Search legacy `sentinel-2-l2a` collection

- The exact legacy item IDs supplied in the task both advertise the requested SAFE `s2:product_uri` and baseline `05.00`.
- The four required reflectance COGs are HTTPS assets in `sentinel-cogs`; SCL is included at 20 m.
- No cloud-probability or `MSK_CLDPRB` asset is advertised in either item.
- The item also exposes original JP2 S3 URIs from `sentinel-s2-l2a`. Those URIs encode tile/date/sequence, not the complete SAFE product name. They are linked from the exact product-matched STAC item, but they are less self-describing than the product URI.
- The legacy item does not publish `storage:schemes` or an item-level requester-pays field. The `sentinel-cogs` bucket is listed as non-requester-pays in the AWS registry.

### AWS original L2A public bucket `sentinel-s2-l2a`

- Exact legacy STAC items expose B02/B03/B04/B08 and SCL as `s3://sentinel-s2-l2a/tiles/...` JP2 assets.
- The asset URIs identify acquisition tile/date/sequence. No `MSK_CLDPRB` asset is advertised. The prior metadata-only inspection of the corresponding `QI_DATA` prefixes found no objects.
- The apparent Requester Pays conflict is bucket-specific:
  - Current AWS Open Data Registry metadata for `sentinel-s2-l2a` says `RequesterPays: False`.
  - The bucket's `GetBucketRequestPayment` response reports `Payer=BucketOwner`.
  - The distinct `sentinel-s2-l2a-zips` archive bucket is marked Requester Pays. That setting must not be transferred to the raw JP2 bucket.
  - A generic Earth Search README statement associates some `s3://` links with requester-pays access. It does not match the current bucket-level registry/configuration evidence for this particular bucket; the specific bucket configuration is the more direct evidence.
- The raw bucket's non-requester-pays status does not demonstrate that a particular client can decode or retrieve its JP2 objects. No raster object was fetched.

### Earth Search Collection 1 `sentinel-2-c1-l2a`

- Both item IDs and exact `s2:product_uri` values are listed above.
- Each item advertises B02/B03/B04/B08 as 10 m, `uint16` COGs with shape `10980 × 10980`, nodata `0`, scale `0.0001`, and offset `-0.1`.
- Each item advertises SCL as a 20 m `uint8` COG and `cloud` as `CLD_20m.tif`, a 20 m `uint8` asset titled “Cloud Probabilities.” The QA assets have the same item, CRS and 20 m grid metadata.
- The cloud asset is a matching same-item cloud-probability product, **not an explicitly identified copy of ESA `MSK_CLDPRB`**. Its derivation and pixel values need inspection in an approved raster-validation stage.
- Item properties include `storage:platform=AWS`, `storage:region=us-west-2`, and `storage:requester_pays=false`. Asset hrefs are HTTPS to `e84-earth-search-sentinel-data`; no item-level `storage:schemes` field is present.
- Anonymous bucket key-list metadata requests for the exact C1 prefixes returned the expected object names and byte sizes, including all four bands, SCL, and CLD. This checks object listing/metadata only; it is not a successful data-object read.

### Microsoft Planetary Computer

- Exact date/tile items are available, with B02/B03/B04/B08 and SCL; the listed assets are unsigned HTTPS Azure Blob URLs.
- Their `s2:product_uri` values are N0212 / baseline `02.12`, not the requested N0500 / `05.00` products. They are the same platform/date/tile observations but **not the exact selected processing products**.
- The item asset lists do not advertise cloud probability or `MSK_CLDPRB`.
- The collection advertises Azure storage through `storage:schemes.azure` (account `sentinel2l2a01`, container `sentinel2-l2`, region `westeurope`). Asset URLs have no embedded SAS query. Microsoft examples use its Planetary Computer signing service to obtain time-limited SAS access; no signing call was made.

## AWS bucket distinctions and costs

| Bucket | Role in this comparison | Requester pays | Recommendation |
|---|---|---:|---|
| `sentinel-s2-l2a` | Original public L2A JP2 objects | No, per current registry and live bucket payment configuration | Technically viable for original JP2s; SCL present, no matching cloud-probability asset found |
| `sentinel-s2-l2a-zips` | Packaged SAFE archives | Yes, per AWS Open Data Registry | Avoid for this bounded use; not needed |
| `sentinel-cogs` | Legacy Earth Search L2A COG assets | No, per AWS Open Data Registry | Usable exact product bands + SCL, but no cloud-probability asset in these items |
| `e84-earth-search-sentinel-data` | Earth Search Collection 1 COG assets | No, per AWS Open Data Registry and C1 item properties | Best candidate: exact N05.00 source identity plus bands, SCL and same-item cloud probability |

“Non-requester-pays” means the bucket does not require the requester-pays mechanism. It is not a guarantee against every possible network, compute, or third-party egress charge; confirm the access route's pricing before any substantial transfer. The AWS Open Data bucket itself requires no account for public access according to the registry. Sentinel data remain subject to the [ESA Sentinel Data Legal Notice](https://sentinel.esa.int/documents/247904/690755/Sentinel_Data_Legal_Notice).

## Decision and unresolved checks

1. Prefer the two C1 items and only their six listed assets per region: B02, B03, B04, B08, SCL, and `cloud` (`CLD_20m.tif`).
2. Keep Bastar and Eastern Arunachal separate. Do not mix their assets or describe the collection as a time-based mosaic.
3. Before any acquisition, obtain approval and perform a small, bounded asset-read test. Verify actual HTTP response, object size/checksum, COG/JP2 decoding, transforms, nodata, CRS, alignment and cloud-layer semantics. Do not assume STAC metadata alone proves raster readability or QA equivalence.
4. If the requirement is specifically to use original ESA `MSK_CLDPRB`, neither inspected Earth Search collection advertises that exact layer. The C1 cloud probability is the available same-item alternative, pending pixel-level validation.

## Sources

- Earth Search legacy Bastar item: https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_44QNG_20210224_1_L2A
- Earth Search legacy Eastern Arunachal item: https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_46RCQ_20210101_1_L2A
- Earth Search C1 Bastar item: https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a/items/S2B_T44QNG_20210224T050117_L2A
- Earth Search C1 Eastern Arunachal item: https://earth-search.aws.element84.com/v1/collections/sentinel-2-c1-l2a/items/S2A_T46RCQ_20210101T043436_L2A
- Microsoft Planetary Computer Bastar item: https://planetarycomputer.microsoft.com/api/stac/v1/collections/sentinel-2-l2a/items/S2B_MSIL2A_20210224T045759_R119_T44QNG_20210224T173935
- Microsoft Planetary Computer Eastern Arunachal item: https://planetarycomputer.microsoft.com/api/stac/v1/collections/sentinel-2-l2a/items/S2A_MSIL2A_20210101T043151_R133_T46RCQ_20210101T210416
- AWS Open Data Registry, Sentinel-2: https://registry.opendata.aws/sentinel-2/
- AWS Open Data Registry, Sentinel-2 L2A COGs: https://registry.opendata.aws/sentinel-2-l2a-cogs/
- AWS Registry live dataset YAMLs: https://raw.githubusercontent.com/awslabs/open-data-registry/main/datasets/sentinel-2.yaml and https://raw.githubusercontent.com/awslabs/open-data-registry/main/datasets/sentinel-2-l2a-cogs.yaml
- Earth Search collection documentation: https://github.com/Element84/earth-search/blob/main/docs/collections/sentinel-2-l2a.md
- Microsoft Planetary Computer Sentinel-2 collection: https://planetarycomputer.microsoft.com/api/stac/v1/collections/sentinel-2-l2a
- Microsoft Planetary Computer SAS signing sample: https://planetarycomputer.microsoft.com/docs/quickstarts/reading-stac/
