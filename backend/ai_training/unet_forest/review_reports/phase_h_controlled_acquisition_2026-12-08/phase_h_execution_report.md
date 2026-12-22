# Phase H – Controlled Multi-Year Satellite Acquisition Report

- **Output Directory:** `D:\Deforestation\backend\ai_training\unet_forest\review_reports\phase_h_controlled_acquisition_2026-12-08`
- **Status:** **SUCCESS** (3/3 initial scenes acquired and validated)

## 1. Acquired Scenes (`512 × 540`, `EPSG:4326`, `B04, B03, B02, B08, SCL`)
| Year | Product ID / Name | Acquisition Date (UTC) | Bytes | SHA-256 | Strict Clear (`SCL ∈ {4,5,6}`) |
| --- | --- | --- | ---: | --- | --- |
| `2022` | `S2B_MSIL2A_20220106T052209_N0510_R062_T43PFN_20240424T163823.SAFE` (`a80e60ab-f714-4f06-aee2-e317916db9ff`) | `2022-01-06T05:22:09.024000Z` | `1,582,968` | `15fc207b7b91fec22fcfa0a3552d628f3b5ffa97851d38b8da168701252c0fb2` | `273,967` (`99.09%`, `0` cloud/shadow) |
| `2025` | `S2C_MSIL2A_20250122T051151_N0511_R019_T43PFN_20250122T084110.SAFE` (`690330b5-511e-48bb-92ef-f546e1804636`) | `2025-01-22T05:11:51.025000Z` | `1,601,723` | `7e68939cfbad0b51596d8dde2b99ae9ebcb8d5b10177fdff223ace0403002741` | `274,939` (`99.44%`, `0` cloud/shadow) |
| `2026` | `S2B_MSIL2A_20260122T051019_N0511_R019_T43PFN_20260122T084749.SAFE` (`37dec314-4194-4ce7-a59a-a39a113e81cf`) | `2026-01-22T05:10:19.024000Z` | `1,586,945` | `76fda0cd55b14b4e0d8d14270b771a36d96f723cd9fade14c30627dda037e07a` | `269,884` (`97.61%`, `4,320` `SCL 0` nodata, `0` cloud/shadow) |

## 2. Budget & Preservation
- **HTTP Requests Used / Remaining:** `7` / `31` (of `38`)
- **Bytes Downloaded / Remaining:** `4,771,636` (`4.55 MB`) / `44,642,449` (`42.57 MB` of `49,414,085` B)
- **Scenes Acquired / Remaining:** `3` / `5` (of `8`)
- **Preservation:** No existing files, checkpoints (`best.pt`, `last.pt`), `normalization.json`, backend, frontend, or database records were modified. No model inference was run.

## 3. Quality & Recommendation
All three years have usable, cloud-free (`0` cloud/shadow pixels) dry-season observations aligned to the `512 × 540` Phase H1/H2.1 grid (`[76.47866666666667, 11.478666666666665, 76.52133333333333, 11.523666666666667]`). The only minor quality note is `4,320` `SCL 0` (nodata) pixels in `2026-01-22`. **Additional scenes are not necessary** unless Phase I evaluation finds those `SCL 0` pixels overlapping `LOSS-0008`.
