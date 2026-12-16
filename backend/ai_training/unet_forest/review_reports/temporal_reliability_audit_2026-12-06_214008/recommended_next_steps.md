# Recommended Next Technical Steps

1. **Prioritize Higher-Confidence Candidates for Verification:** Focus manual/multi-date inspection on `LOSS-0008` (`1.2402 ha`, `mean_prob_drop = 0.5683`, `NDVI -0.1823`) and `LOSS-0526` (`1.6089 ha`, `mean_prob_drop = 0.4647`, `NDVI -0.0634`).
2. **Acquire Per-Pixel Cloud/Shadow QA (with User Approval):** When querying Copernicus Sentinel-2 L2A for live monitoring, request the `SCL` band alongside `B04, B03, B02, B08` so clouds/shadows (`SCL ∈ {3, 8, 9, 10}`) are masked per pixel.
3. **Use Multi-Date Time Series Instead of Two Annual Composites:** Compare at least 2–3 cloud-free observations per year (or SAR backscatter) to distinguish persistent clearing from seasonal phenology before issuing automated alerts.
4. **Apply Minimum Probability-Drop + MMU Filtering:** Require both spatial contiguity (≥ 5–10 pixels) and a strong probability drop (`Δp ≥ 0.40`) plus negative NDVI shift before surfacing candidates as alerts.
