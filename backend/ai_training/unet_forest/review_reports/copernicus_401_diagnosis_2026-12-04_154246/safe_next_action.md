# Safe Next Action

## Minimum action

The project owner must resolve download authorization before another transfer attempt:

1. Confirm with CDSE account administration/support whether this existing `sh-...` client-credentials client is authorized for OData product-file downloads. Token issuance and generic `copernicus-general` roles are not proof of that permission.
2. If the OData service requires the documented account flow, the account holder must run the official `cdse-public` password grant locally (including TOTP if required) using a secure local prompt/approved secret store. The existing `.env` contains no username/password keys, and no password was available or used in this task. Do not paste credentials or tokens into chat and do not place a password in project configuration without separate approval.
3. After the grant/entitlement is confirmed, use the catalogue OData base shown in the official notebook for the exact UUID-based Nodes `$value` route. Handle redirects explicitly and safely. Retry only after resolving the access question; do not repeat the same download probe.

If account-password authentication is unavailable or not acceptable, ask CDSE to confirm/enable an OAuth client grant and OData download permission for the existing client. Do not register a new account/client or change credentials as part of this diagnosis.

## Feasibility

Individual asset retrieval remains **technically feasible in the documented OData workflow**: the official notebook shows traversing Nodes to retrieve individual band files, rather than requiring a full SAFE archive. Retrieval with these exact existing credentials remains **unverified and currently blocked**. No full-product fallback should be used.

## What was not done

No `$value` requests, range requests, imagery downloads, full SAFE downloads, credential changes, `.env` edits, package installations, application changes, or dataset/model operations were performed in this diagnostic.
