# Copernicus OData HTTP 401 Diagnosis

Assessment: 2026-12-04  
Scope: authentication and endpoint diagnosis only; no raster content retrieved.

## Conclusion

The precise server-side reason for the prior HTTP 401 is **not confirmed**: the prior run did not read or retain the error response body, and this diagnostic did not call any content (`$value`) endpoint. The 401 cannot be attributed conclusively to a missing asset, token audience, account entitlement, or a redirect destination.

Two concrete mismatches make an authentication/route issue likely:

1. The prior content requests started at `download.dataspace.copernicus.eu`. The official CDSE OData notebook constructs the initial individual-file Nodes `$value` request using `https://catalogue.dataspace.copernicus.eu/odata/v1`. It then documents redirects from that request. The earlier `download`-host request was not the documented initial route.
2. The token was obtained with OAuth `grant_type=client_credentials`, using the application's `COPERNICUS_CLIENT_ID` / `COPERNICUS_CLIENT_SECRET`. The official OData download examples use `grant_type=password` and `client_id=cdse-public`, with a CDSE account username/password (and TOTP where applicable). The existing application grant is not the documented OData download grant.

Either mismatch could explain the 401; both may apply. The authenticated party/authorization claims also do not show an explicit download audience or download-specific role, but JWT claims alone do not prove a resource authorization decision.

## Evidence

- Token endpoint returned HTTP 200 for `client_credentials`; token expiry was 1,800 seconds.
- Decoded allowlisted JWT fields in memory: issuer `https://identity.dataspace.copernicus.eu/auth/realms/CDSE`; `aud` absent; `azp` is an `sh-...` application client identifier; scope `email profile user-context`; roles `copernicus-general`, `copernicus-general-quota`, `default-roles-cdas`, `offline_access`, `org-stac-240_rpm`, `uma_authorization`. The payload was decoded locally only; its signature was not independently verified. Token was not printed, saved or sent to a different endpoint during claim inspection.
- The previous acquisition run recorded 405 for `HEAD` and 401 for ranged `GET` on all 12 individual content URLs. It read no raster response bytes.
- This diagnostic confirmed the `.env` key names for client ID and client secret exist; `CDSE_USERNAME` and `CDSE_PASSWORD` keys are absent. Values were never displayed.
- Unauthenticated direct file-node metadata GETs in this local shell returned 401 on both catalogue and download hosts. This does not invalidate the earlier metadata-only inventory; it means these local requests cannot independently establish public node access in the current network context.

## Confirmed versus inferred

**Confirmed:** the previous token used the client-credentials grant; official OData download examples document the password grant; the prior content URLs used the download hostname instead of the catalogue hostname shown by the official sample; HEAD was rejected with 405; content probes returned 401; no file content was obtained.

**Likely, not proven:** the 401 is due to the wrong initial OData host, the client-credentials token not being authorized for OData downloads, or both.

**Unverified:** whether the `sh-...` client can be separately enabled for OData downloads; exact 401 error reason; actual content redirect chain and redirect-host authorization behavior.
