# Phase E – Controlled Execution Plan (For Future Phase F)

## 1. Preconditions & Approval Gates
- **Gate 1 (Mandatory):** Explicit user approval to enable network access and run the Phase F acquisition script.
- **Gate 2:** Verify DNS resolution for `identity.dataspace.copernicus.eu`, `catalogue.dataspace.copernicus.eu`, and `sh.dataspace.copernicus.eu`.
- **Gate 3:** Pilot batch of **2 observations** (1 from Jan–Mar 2020, 1 from Jan–Mar 2021) before expanding up to the 10-observation cap.

## 2. Proposed Execution Sequence
1. **Search Catalogue:** Query OData for `S2MSI2A` intersecting `[76.478667, 11.478667, 76.521333, 11.521333]` in Jan–Mar windows (`cloudCover ≤ 15%`).
2. **Download Clipped AOI:** Fetch `512 × 512` GeoTIFFs (`B04, B03, B02, B08` as `UINT16` + `SCL` as `UINT8`) via Sentinel Hub Processing API into a new timestamped folder under `review_reports/`.
3. **Validate Metadata & Grid:** Verify `EPSG:4326`, `512 × 512`, `scales = 0.0001`, and valid `SCL` classes.
4. **Apply SCL Cloud/Shadow Masking:** Mask `SCL ∈ {0 (no data), 1 (saturated/defective), 3 (cloud shadow), 8 (cloud med), 9 (cloud high), 10 (thin cirrus), 11 (snow/ice)}`.
5. **Run Existing U-Net (`best.pt`):** Apply frozen `normalization.json` without retraining; compute forest probabilities and NDVI per date.
6. **Temporal Persistence Analysis:** Evaluate `LOSS-0008` and `LOSS-0526` across 2020–2026 to classify persistent disturbance vs. seasonal/cloud artifacts.

## 3. Failure Handling & Rollback
- Fail fast on DNS/401/403; exponential backoff (`2s, 6s`, max 2 retries) on `429/5xx`.
- Write all downloads to a dedicated Phase F directory; if any step fails, delete partial `.tmp` files without touching `source_data/`, `best.pt`, `normalization.json`, or prior reports.
