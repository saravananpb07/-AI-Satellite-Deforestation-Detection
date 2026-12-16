# False-Change Analysis (Phases C4 & C6)

- **Audit Directory:** `D:\Deforestation\backend\ai_training\unet_forest\review_reports\temporal_reliability_audit_2026-12-06_214008`

## 1. Sources of False Forest-Loss Risk
1. **Boundary & Threshold Instability:** Across the `512 × 512` window, gross loss (`58.97 ha`) and gross gain (`57.52 ha`) nearly cancel out (`-1.45 ha` net), and net change flips sign across thresholds (`+7.19 ha` at `0.4`, `-1.45 ha` at `0.5`, `-13.56 ha` at `0.6`).
2. **Annual Composite Differences (`V1.0.0` vs. `V2.0.0`):** `B02_Blue` (`+4.42%`) and `B03_Green` (`+3.09%`) increased slightly more than `B04_Red` (`+1.16%`) and `B08_NIR` (`+2.26%`), while global mean NDVI remained nearly flat (`0.6957 → 0.6966`).
3. **Phenology / Management / Uncertain Transitions:** Four-band annual median composites cannot separate deciduous leaf-off, agricultural/plantation cycles, or moisture stress from permanent clearing. For example, `LOSS-0520` showed a probability drop (`-0.2016`) despite an **increase** in NDVI (`+0.0567`), indicating model boundary instability rather than vegetation removal.
4. **Missing Cloud/Shadow QA:** No SCL or cloud-probability layer exists locally to rule out shadow/haze effects.
