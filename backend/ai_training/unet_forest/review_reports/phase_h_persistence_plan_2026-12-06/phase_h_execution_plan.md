# Phase H – Execution Plan (Requires Explicit Approval)

## 1. Approval Gate
- **STOP:** No network requests, OAuth2 auth, or downloads are authorized in Step 1. Explicit user approval is required before Step 2.

## 2. Step 2 Execution Sequence (Upon Approval)
1. **Catalogue Search:** Query CDSE OData for `S2MSI2A` (`Jan 1 – Mar 31` for `2022, 2025, 2026`, `cloudCover ≤ 15%`) intersecting `[76.478667, 11.478667, 76.521333, 11.521333]`.
2. **Bounded Download:** Stream up to `8` clips (`2022: ≤3`, `2025: ≤3`, `2026: ≤2`) of `512 × 512 × 5` (`B04, B03, B02, B08, SCL`) via Sentinel Hub Processing API, enforcing `≤ 47.12 MB` bytes and `≤ 38` HTTP requests.
3. **Validate & Mask:** Verify SHA-256, `EPSG:4326`, transform, and apply strict `SCL ∈ {4, 5, 6}` & `DN > 0` quality masking.
4. **U-Net & NDVI Time Series:** Run unchanged `best.pt` + frozen `normalization.json` on each valid scene and classify `LOSS-0008` per `phase_h_persistence_assessment_protocol.md`.
