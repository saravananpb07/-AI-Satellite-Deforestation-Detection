# Phase G – SCL-Aware Temporal Re-Evaluation Report

- **Output Directory:** `D:\Deforestation\backend\ai_training\unet_forest\review_reports\phase_g_temporal_reevaluation_2026-12-06`
- **Overall Classification:** **SUCCESS**

---

## 1. Input & Quality Mask Summary (Steps G1–G2)
- Both Phase F GeoTIFFs (`2020-01-22` and `2021-02-02`) passed SHA-256 verification and share identical `512 × 512` `EPSG:4326` transforms.
- **SCL Distribution (`262,144` px each):**
  - `2020-01-22`: `SCL 4 (Veg): 238,482 (90.97%)`, `SCL 5 (Non-veg): 21,254 (8.11%)`, `SCL 2 (Dark): 2,396 (0.91%)`, `SCL 7 (Uncl): 12 (0.00%)` — **0 cloud/shadow pixels**.
  - `2021-02-02`: `SCL 4 (Veg): 240,893 (91.89%)`, `SCL 5 (Non-veg): 20,005 (7.63%)`, `SCL 2 (Dark): 1,240 (0.47%)`, `SCL 7 (Uncl): 6 (0.00%)` — **0 cloud/shadow pixels**.
- **Strict Quality Intersection (`SCL ∈ {4, 5, 6}`):** `259,486` / `262,144` px (`98.99%` valid; `2,658` dark/unclassified pixels excluded).

## 2. U-Net Inference & Temporal Comparison (Steps G4–G5, `EPSG:32643`)
- **2020-01-22 Forest Cover:** `93.80%` (valid `SCL` mask)
- **2021-02-02 Forest Cover:** `89.23%` (valid `SCL` mask)
- **SCL-Filtered Intersection (`259,486` px):**
  - Stable Forest: `229,986` px | Stable Non-Forest: `14,534` px
  - Potential Loss: `13,402` px (`112.3013 ha`) | Potential Gain: `1,564` px (`13.1054 ha`) | Net: `-99.1958 ha`

## 3. Candidate Re-Evaluation (Steps G6 & G9)
- **`LOSS-0008` (`1.2402 ha`, `148/148` valid):** `prob 0.9997 → 0.4193` (`Δp = 0.5804`), `NDVI 0.7837 → 0.4334` (`-0.3503`), `108/148` px loss, `43` px shifted to `SCL 5` (Non-vegetated) → **`STRONGER SUPPORTING EVIDENCE`**.
- **`LOSS-0526` (`1.6089 ha`, `192/192` valid):** `prob 0.9819 → 0.8190` (`Δp = 0.1629`), `NDVI 0.7513 → 0.7211` (`-0.0302`), only `4/192` px loss (`188` stable forest, 100% `SCL 4`) → **`SIGNAL NOT REPRODUCED`**.
