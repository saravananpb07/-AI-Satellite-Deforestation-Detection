# Annual Median Composites vs. Individual SCL-Filtered Observations (Phase G7)

| Aspect | A. Annual Median Composites (Phase B) | B/C. Individual SCL-Filtered L2A (Phase G) |
| --- | --- | --- |
| **Dates** | 2020 (`V1.0.0`) vs. 2021 (`V2.0.0`) | `2020-01-22` vs. `2021-02-02` |
| **Quality Mask** | Nodata only (`DN > 0`) | Strict `SCL ∈ {4, 5, 6}` (`259,486` / `262,144` px = `98.99%`) |
| **2020 → 2021 Cover** | `86.51% → 86.44%` | `93.80% → 89.23%` |
| **Gross Loss / Gain** | `58.97 ha` / `57.52 ha` (`-1.45 ha` net) | `112.30 ha` / `13.11 ha` (`-99.20 ha` net) |
| **`LOSS-0008`** | `Δp = 0.5683`, `ΔNDVI = -0.1823` | **`108/148` px loss, `Δp = 0.5804`, `ΔNDVI = -0.3503`, `43` px `SCL 5`** |
| **`LOSS-0526`** | `Δp = 0.4647`, `ΔNDVI = -0.0634` | **`4/192` px loss (`188` stable), `Δp = 0.1629`, `ΔNDVI = -0.0302`, all `SCL 4`** |

**Key Finding:** Dry-season single-date SCL-filtered L2A imagery **strongly corroborates `LOSS-0008`** (including ESA `SCL` flipping from 100% Vegetation to `43` Non-vegetated pixels) while **`LOSS-0526` was not reproduced** on `2021-02-02` (`188/192` px remained stable forest in `SCL 4`). Note that `2021-02-02` is ~11 days later in the dry season than `2020-01-22`, contributing to broader dry-season phenological leaf-off across the `512 × 512` window (`-99.20 ha` net).
