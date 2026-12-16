# Verification G — Annual Composite vs. Individual-Date Reconciliation

## 1. Reproducibility of Earlier Annual-Composite Results
- Phase B (`temporal_change_detection_2020_2021_2026-12-06_213555`) reported `58.9661 ha` loss, `57.5165 ha` gain, and `-1.4496 ha` net change. Phase C (`area_calculation_verification.json`) independently reproduced `7,037` loss px (`58.9661 ha`) and `6,864` gain px (`57.5165 ha`) from the saved GeoTIFFs.

## 2. Why Individual-Date Results Differ (`112.30 ha` Loss / `-99.20 ha` Net)
- **Supported by Artifacts:**
  1. **Observation Dates & Reflectance:** `2021-02-02` is 11 days later in the dry season than `2020-01-22`, and `inference_metrics.json` documents lower visible/NIR reflectance on `2020-01-22` (`B04=0.03361, B08=0.22972`) vs. `2021-02-02` (`B04=0.04605, B08=0.28383`) compared to the annual median composites (`B04~0.052, B08~0.290`).
  2. **Quality Masking:** Phase G applied strict `SCL ∈ {4, 5, 6}` masking (`259,486` common valid px), whereas annual composites had no `SCL` band (`262,144` px).
  3. **Candidate-Level Divergence:** `LOSS-0008` is corroborated by both methods (`108/148` px loss, `43` px `SCL 4 → 5`), whereas `LOSS-0526` (`4/192` px loss, `192/192` `SCL 4`) was an artifact in the annual composite comparison.
- **Remaining Hypotheses:** Broader `-99.20 ha` net dry-season reduction across the full `512 × 512` window is likely driven by deciduous phenology and solar/atmospheric differences between `2020-01-22` and `2021-02-02`, which cannot be fully separated with only two dates.
