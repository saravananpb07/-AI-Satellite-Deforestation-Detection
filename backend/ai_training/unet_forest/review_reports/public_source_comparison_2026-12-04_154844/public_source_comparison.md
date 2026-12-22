# Free Public Sentinel-2 Sources for Independent Validation

**Project:** `D:\Deforestation`  
**Investigation date:** 2026-12-04  
**Scope:** Metadata and documentation only. No imagery assets or raster bytes were retrieved. No packages, project files, credentials, datasets, or models were changed.

## Executive recommendation

Use the public AWS Sentinel-2 L2A catalog through the Earth Search STAC API as the first source to validate, subject to a user-approved bounded asset-read test. It provides exact STAC items for both existing N0500 product names, the four 10 m bands, and SCL from each same item. The STAC metadata and AWS object listings were readable without credentials. The source is based on openly licensed Copernicus Sentinel data.

This is a strong metadata-backed alternative, not yet proof that the imagery bytes can be fetched from this machine without charge: this audit deliberately did not request asset content. Also, the AWS Open Data Registry says the L2A bucket needs no AWS account, while the linked older RODA readme still calls that bucket Requester Pays. Resolve that documentation discrepancy with a small approved retrieval before relying on the raw bucket. Avoid the explicitly Requester Pays `sentinel-s2-l2a-zips` bucket.

Earth Search exposes a matching SCL asset, but its item does **not** expose `MSK_CLDPRB` or a separate cloud-probability asset. SCL is a same-observation cloud/shadow classification layer and meets the stated preference for SCL or an equivalent. If a cloud-probability threshold is mandatory, Google Earth Engine offers a same-index cloud-probability join, but needs a registered Google Cloud project and authenticated user/service identity.

## Exact item cross-checks

| Candidate | Earth Search STAC item | Matching OData SAFE `s2:product_uri` | Selected identity fields |
|---|---|---|---|
| Bastar | [`S2B_44QNG_20210224_1_L2A`](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_44QNG_20210224_1_L2A) | `S2B_MSIL2A_20210224T045759_N0500_R119_T44QNG_20230603T034756.SAFE` | S2B; MGRS 44QNG; processing baseline 05.00; granule `S2B_OPER_MSI_L2A_TL_S2RP_20230603T034756_A020737_T44QNG_N05.00` |
| Eastern Arunachal | [`S2A_46RCQ_20210101_1_L2A`](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_46RCQ_20210101_1_L2A) | `S2A_MSIL2A_20210101T043151_N0500_R133_T46RCQ_20230224T084621.SAFE` | S2A; MGRS 46RCQ; processing baseline 05.00; granule `S2A_OPER_MSI_L2A_TL_S2RP_20230224T084621_A028873_T46RCQ_N05.00` |

These are exact product-identity matches via `s2:product_uri`, not a claim that a date-filtered mosaic is the product. Earth Search's STAC `datetime` can differ from the timestamp embedded in the SAFE name; use the product URI, granule ID, platform, tile, and processing baseline as the provenance key. A broad bbox/date search can return multiple items: select and record the exact item, then use its own assets without a mosaic/median operation.

For both items, metadata reports B02/B03/B04/B08 as UInt16 10 m assets with 10,980 × 10,980 dimensions, and SCL as UInt8 at 20 m with 5,490 × 5,490 dimensions. The item reports EPSG:32644 for Bastar and EPSG:32646 for Eastern Arunachal. The four reflectance-band assets share each item's 10 m grid; SCL is co-located at 20 m. These are STAC metadata checks only, not raster decoding or pixel validation.

The public `sentinel-s2-l2a` bucket listing was queried only for the specific tile/sequence prefixes. It lists the JP2 B02/B03/B04/B08 and SCL objects for both products. `QI_DATA/` prefix listing returned zero objects for those tile paths, and neither Earth Search item exposes `MSK_CLDPRB`. Therefore this route has verified matching SCL, not matching cloud-probability data.

## Provider comparison

### AWS Open Data Registry / Earth Search

- **Free and license:** Sentinel data are stated to be free, full, and open under the Copernicus Sentinel Data Legal Notice. The AWS registry currently lists `sentinel-s2-l2a` with `--no-sign-request` and “No AWS account required”; it identifies the separate L2A ZIP archive bucket as Requester Pays.
- **Authentication:** Earth Search STAC metadata was queryable without an account. AWS S3 bucket listings for the specific tile prefixes also returned object-key metadata without credentials. Asset-byte access was not tested.
- **Required bands and QA:** Both exact STAC items contain B02/B03/B04/B08, all at 10 m, and same-item SCL at 20 m. No CLP/CLDPRB asset is advertised for these items. The listed SCL can support same-scene cloud/shadow classification; it is not a probability raster.
- **Exact selection and AOI:** STAC supports scene/item search by spatial extent and date. The exact product URI, item ID, MGRS tile, processing baseline, and granule ID are available for deterministic post-search selection. STAC search is discovery, not permission to mosaic arbitrary results.
- **Access constraints/cost:** The AWS registry gives a no-account access path for the L2A bucket and the Sentinel data license is open. However, the linked RODA L2A readme still says the L2A bucket is Requester Pays. This conflicts with the current registry entry. The metadata listing succeeded anonymously, but no raster GET was made, so actual asset retrieval/cost is not confirmed here. Avoid the explicitly Requester Pays ZIP bucket and any AWS compute that could introduce separate charges.
- **Normalization caveat:** Earth Search reflectance assets report scale `0.0001`, offset `-0.1`, and `earthsearch:boa_offset_applied=true`. Respect asset metadata and compare the resulting representation to the existing training input pipeline before use; do not apply the BOA offset twice or alter `normalization.json`.
- **Assessment:** Best fit, pending approval for a bounded read-only acquisition test and resolution of the bucket documentation/cost caveat.

### Google Earth Engine

- **Free and license:** Earth Engine states it is free for research, education, and nonprofit use. Noncommercial registration does not require billing configuration. Commercial usage may require paid access; do not assume the free tier applies to commercial use.
- **Authentication:** Requires a Google Account and a Google Cloud project registered for commercial or noncommercial use, with the Earth Engine API enabled and the caller authorized. It is not accountless, but it does not require a Copernicus account-password workaround.
- **Required bands and QA:** `COPERNICUS/S2_SR_HARMONIZED` supplies B2/B3/B4/B8 at 10 m and SCL at 20 m. `COPERNICUS/S2_CLOUD_PROBABILITY` supplies a 0–100 UInt8 probability band at 10 m; Google's catalog example joins the two collections on `system:index`.
- **Exact selection and AOI:** Filter by bounds/date, identify one desired image, then use its stable `system:index`/scene metadata and join the same-index cloud-probability item. This is distinct from reducing a collection with `median()` or mosaicking multiple dates. It is an exact image selection within the EE catalog, not an OData UUID filter.
- **Constraints/license:** Earth Engine has project-level usage quotas and execution/export limits; consult current quotas before large exports. Sentinel imagery remains subject to Copernicus data terms. Noncommercial access is the plausible free path.
- **Assessment:** Strong option if matching cloud probability is essential and the user already has an authorized noncommercial EE project; adds project registration, OAuth, quotas, and cloud execution.

### Microsoft Planetary Computer

- **Free and license:** Sentinel data are Copernicus data; the collection links to the Sentinel Data Legal Notice. The STAC collection metadata has a `proprietary` license label, which is not self-explanatory alongside that link. Confirm current service/data terms before relying on it as unambiguously free.
- **Authentication:** STAC metadata searches were publicly readable. STAC assets are Azure Blob COG URLs. Asset signing/access requirements were not tested: the official docs path returned a JavaScript application shell in this audit, so accountless SAS behavior and quotas remain unverified. No SAS token was requested or exposed.
- **Required bands and QA:** Search results showed B02/B03/B04/B08 at 10 m and SCL at 20 m. No matching cloud-probability asset was observed in the item metadata.
- **Exact selection and AOI:** STAC supports bbox/date discovery and item-level asset retrieval. The metadata-only queries made here returned neighboring MGRS tiles (`44QPH` and `46RDQ`) with processing baseline N0212, not the target N0500 products/tiles. Thus this audit did not establish exact matching of the two target products through Planetary Computer.
- **Assessment:** Technically promising, but weaker evidence on exact-product match, asset authentication, and service/license terms; do not choose it ahead of AWS without resolving those items.

### Existing Copernicus Data Space OData

- Sentinel products remain openly licensed, and OData supports exact product identification. However, the existing workflow's authenticated individual-asset requests returned HTTP 401 despite successful token issuance. Prior diagnosis did not confirm the server-side cause.
- Preserve the existing integration. This public-source recommendation is an alternative access path, not a reason to remove or rewrite it.

## Suitability for independent evaluation

Both Bastar and Eastern Arunachal have exact, same-product public catalog items with the required four bands and SCL. The items identify the original product and granule rather than only a date window. Their geographically separate regions remain candidates; provider suitability does not itself establish split independence. Before adding any independent test data, compare the chosen AOI/patch extents against existing training and validation regions and preserve the established spatial buffers.

The source metadata indicates individual observations, not annual cloud quality. Actual cloud/clear-pixel percentages, asset decoding, source-to-training radiometry, and valid patch yield remain unmeasured because no imagery bytes were retrieved.

## Official and catalog references

- [AWS Open Data Registry: Sentinel-2](https://registry.opendata.aws/sentinel-2/)
- [AWS/RODA Sentinel-2 L2A readme](https://roda.sentinel-hub.com/sentinel-s2-l2a/readme.html) (contains the Requester Pays statement noted above)
- [Earth Search STAC API](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a)
- [Bastar Earth Search item JSON](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_44QNG_20210224_1_L2A)
- [Eastern Arunachal Earth Search item JSON](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_46RCQ_20210101_1_L2A)
- [Earth Engine Sentinel-2 SR Harmonized catalog](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED)
- [Earth Engine Sentinel-2 Cloud Probability catalog](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_CLOUD_PROBABILITY)
- [Earth Engine access requirements](https://developers.google.com/earth-engine/guides/access)
- [Earth Engine usage and quotas](https://developers.google.com/earth-engine/guides/usage)
- [Microsoft Planetary Computer Sentinel-2 L2A STAC collection](https://planetarycomputer.microsoft.com/api/stac/v1/collections/sentinel-2-l2a)
- [Copernicus Sentinel Data Legal Notice](https://sentinel.esa.int/documents/247904/690755/Sentinel_Data_Legal_Notice)
