# Phase E – Sentinel-2 Acquisition Feasibility

- **Classification:** **FEASIBLE WITH LIMITATIONS**
- **Plan Directory:** `D:\Deforestation\backend\ai_training\unet_forest\review_reports\phase_e_acquisition_plan_2026-12-06`

## 1. Data Source & Product Requirements
- **Source:** Copernicus Data Space Ecosystem (CDSE) — OData Catalogue + Sentinel Hub Processing API.
- **Product:** Sentinel-2 MSI Level-2A (`S2MSI2A`), surface reflectance.
- **Required Bands:** `B04 (Red)`, `B03 (Green)`, `B02 (Blue)`, `B08 (NIR)` at 10 m (`UINT16`, scaled by `10000`), plus `SCL` (Scene Classification Layer, `UINT8`, native 20 m resampled to 10 m).

## 2. Temporal & Date-Selection Strategy
- **Years Targeted:** `2020`, `2021`, `2022`, `2025`, and `2026` (if available).
- **Preferred Window:** Dry season (`Jan 1 – Mar 31`) in the Nilgiri / Western Ghats region to minimize monsoon cloud cover and keep phenology comparable across years.
- **Observation Count & Cloud Cap:** `1–2` scenes/year (max `10` total), scene-level cloud cover `≤ 15%`.
- **Availability Status:** **UNVERIFIED** (offline planning phase — no network calls made).
- **Comparability Note:** Single-date L2A scenes reflect instantaneous solar/atmospheric geometry and cannot be assumed radiometrically identical to the 2020/2021 annual median composites; they must be compared against each other using identical `SCL` masking and frozen `normalization.json`.

## 3. Optional Sentinel-1 SAR Assessment
- **Preferred Product:** Sentinel-1 GRD (IW mode, `VV + VH` polarizations, terrain-corrected & radiometrically calibrated).
- **Value:** All-weather structural canopy backscatter independent of optical clouds.
- **Priority:** Secondary/optional — prioritize Sentinel-2 L2A (`B02, B03, B04, B08, SCL`) first.
