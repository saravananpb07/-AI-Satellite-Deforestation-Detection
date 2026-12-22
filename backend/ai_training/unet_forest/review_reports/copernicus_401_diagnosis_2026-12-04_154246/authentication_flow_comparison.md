# Copernicus Authentication Flow Comparison

| Item | Existing project flow | Official OData download example |
|---|---|---|
| Grant | `client_credentials` | `password` |
| Client ID | Existing `COPERNICUS_CLIENT_ID` (JWT `azp` has an `sh-...` form) | `cdse-public` |
| Credential inputs | OAuth client ID and secret | CDSE account username and password; TOTP may be supplied when required |
| Token endpoint | `https://identity.dataspace.copernicus.eu/auth/realms/CDSE/protocol/openid-connect/token` | Same CDSE identity endpoint |
| Demonstrated use | Existing satellite service obtains this token for its Sentinel Hub Process API calls | CDSE documentation uses the account token in an OData session for product-file retrieval |
| Outcome in this task | Token issuance succeeded (HTTP 200); prior OData content GETs were rejected (401) | Not attempted: no account password/TOTP was found among authorized existing configuration |

The endpoint being the same does not make the grants or resulting authorization interchangeable. A successful OAuth token response proves that the client authenticated to the identity provider; it does not prove that the token is authorized for OData product content.

The in-memory JWT payload showed:

- `iss`: `https://identity.dataspace.copernicus.eu/auth/realms/CDSE`
- `aud`: absent
- `azp`: an `sh-...` OAuth client identifier
- `scope`: `email profile user-context`
- role names: `copernicus-general`, `copernicus-general-quota`, `default-roles-cdas`, `offline_access`, `org-stac-240_rpm`, `uma_authorization`
- expiry: 1,800 seconds from issuance

No explicit OData-download audience or download-specific role was present in the inspected allowlisted claims. This is a clue, not definitive proof of insufficient entitlement; authorization can also be enforced server-side.

**Existing credentials are not sufficient for the documented password grant.** The local `.env` has the client ID/secret keys, but no CDSE username/password keys. The password flow was not attempted and no account password was requested or used. If CDSE confirms the client-credentials grant is supported for OData download, the existing client may be usable after proper authorization; that support is currently unverified.

Sources:

- [CDSE Token Generation](https://documentation.dataspace.copernicus.eu/APIs/Token.html)
- [CDSE OData API](https://documentation.dataspace.copernicus.eu/APIs/OData.html)
- [Official OData basics/download notebook](https://documentation.dataspace.copernicus.eu/notebook-samples/geo/odata_basics.html)
- [Existing Copernicus authentication report](../auth_check_2026-12-03_153728/authentication_report.md)
