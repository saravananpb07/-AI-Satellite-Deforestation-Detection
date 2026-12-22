# Reliability & False-Change Assessment (2020–2021 Temporal Analysis)

- **Output Directory:** `D:\Deforestation\backend\ai_training\unet_forest\review_reports\temporal_change_detection_2020_2021_2026-12-06_213555`
- **Final Classification:** **PARTIALLY EXECUTED**

## 1. Signal vs. Noise Analysis
- **Gross Potential Loss:** `7,037` px (`58.9661 ha`) across `556` connected components (`277` ≥ 5-pixel MMU)
- **Gross Potential Gain:** `6,864` px (`57.5165 ha`)
- **Net Change:** `-1.4496 ha` (`-0.08%` relative to 2020 forest cover)

The near-symmetry between gross potential loss (`58.97 ha`) and gross potential gain (`57.52 ha`) indicates that a large fraction of pixel-level `Forest ↔ Non-Forest` transitions are boundary/edge fluctuations, phenological differences between the 2020 (`V1.0.0`) and 2021 (`V2.0.0`) annual median composites, or model classification variance rather than confirmed large-scale deforestation.

## 2. Potential Sources of False Forest-Loss Detections
1. **No Per-Pixel Cloud / Shadow QA Mask:** Neither `sentinel2_rgbnir_2020_N11E076.tif` nor `sentinel2_rgbnir_2021_N11E076.tif` includes a Sentinel-2 SCL band. Nodata masking (`DN == 0`) only excludes missing observations, not residual cloud haze or topographic/cloud shadows.
2. **Annual Composite Processing Differences:** 2020 uses ESA WorldCover `algorithm_version V1.0.0` while 2021 uses `V2.0.0`, which can introduce subtle radiometric/compositing differences.
3. **Seasonal Vegetation & Agriculture:** Deciduous leaf-off periods, agroforestry/plantation harvesting, or moisture stress in the Nilgiri/Mudumalai region can reduce NIR reflectance and flip borderline pixels.
4. **Threshold Sensitivity:**
   - `0.4`: Loss = `46.8997 ha`, Gain = `54.0893 ha`, Net = `+7.1896 ha`
   - `0.5` (primary): Loss = `58.9661 ha`, Gain = `57.5165 ha`, Net = `-1.4496 ha`
   - `0.6`: Loss = `73.5715 ha`, Gain = `60.0136 ha`, Net = `-13.5579 ha`
   Net change reverses sign between `0.4` and `0.5`, confirming sensitivity near the decision boundary.
5. **Model & Training Overlap:** The U-Net was trained on 2021 imagery; any 2021-specific calibration does not guarantee identical calibration on 2020 composites.

## 3. Conclusion
A `Forest → Non-Forest` transition here is a **potential forest-loss candidate only** and **not** sufficient evidence of illegal deforestation. Larger contiguous clusters with high probability drops (e.g., `LOSS-0526`: `1.6089 ha`, `mean_prob_drop = 0.4647`; `LOSS-0008`: `1.2402 ha`, `mean_prob_drop = 0.5683`) warrant multi-date optical/SAR or high-resolution visual verification.
