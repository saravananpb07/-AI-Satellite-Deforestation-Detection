# Regional Comparison and Recommendation

## Outcome

**No region can be recommended as the stronger independent test area from this stage.** Both exact product identities and the prior metadata-level asset inventory are known, but selective raster retrieval was blocked before any file content was acquired.

| Criterion | Bastar | Eastern Arunachal |
|---|---|---|
| Exact UUID and expected asset paths | Match the previous manifest | Match the previous manifest |
| Authentication token issuance | OAuth HTTP 200 | OAuth HTTP 200 |
| Individual asset content endpoint | Range probe HTTP 401 | Range probe HTTP 401 |
| Assets acquired / decoded | 0 / 6; not tested | 0 / 6; not tested |
| Raster grid, nodata and common footprint | Not measured | Not measured |
| Actual AOI clear-pixel percentage | Not computed | Not computed |
| Valid 256 × 256 patch yield | Unknown | Unknown |
| Geographic separation from existing train/validation | Prior spatial-footprint review found it independent | Prior spatial-footprint review found it independent |

The HTTP 401 responses are an access blocker, not evidence that either scene is cloudy, invalid, or unsuitable. Earlier time-window statistics and catalogue cloud metadata are not substituted for exact-product raster measurements.

## Recommendation and next step

Do not select a winner or proceed to independent-test dataset generation. The project owner should resolve why the issued CDSE token is rejected by individual OData asset-content requests, using the official account/client entitlement and endpoint documentation. Do not share secrets in chat, alter `.env`, or try full SAFE archive downloads. After content access is authorized, repeat the bounded 12-asset acquisition and perform the planned raster and pixel checks before making a regional recommendation.

No WorldCover files, dataset shards, normalization data, checkpoints, model files, backend, or frontend were changed. No training, inference, or model evaluation was run.
