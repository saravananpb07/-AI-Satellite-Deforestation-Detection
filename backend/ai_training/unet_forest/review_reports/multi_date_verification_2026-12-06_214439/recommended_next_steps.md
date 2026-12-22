# Recommended Next Steps & Required Data (Approval Required Before Download)

To complete multi-date persistence verification for `LOSS-0008` and `LOSS-0526`, explicit user approval is required to acquire:

1. **Copernicus Sentinel-2 L2A Individual Scenes**
   - **Bands:** `B04, B03, B02, B08, SCL` (10 m / 20 m resampled to 10 m)
   - **AOI Bounding Box (`EPSG:4326`):** `76.478°E – 76.522°E`, `11.478°N – 11.522°N` (covers both `LOSS-0008` and `LOSS-0526` with surrounding stable forest context)
   - **Dates:** Comparable dry-season cloud-free acquisitions (e.g., Jan–Mar 2020, Jan–Mar 2021, Jan–Mar 2022, and recent 2025/2026 scenes)
2. **Optional Sentinel-1 GRD (IW mode, VV + VH)**
   - Same AOI and 2020–2022+ date range for all-weather structural backscatter verification.
