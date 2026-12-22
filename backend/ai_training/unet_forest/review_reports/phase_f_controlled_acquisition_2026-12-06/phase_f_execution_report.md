# Phase F – Controlled Satellite Data Acquisition Report (2-Scene Pilot)

- **Output Directory:** `D:\Deforestation\backend\ai_training\unet_forest\review_reports\phase_f_controlled_acquisition_2026-12-06`
- **Final Classification:** **SUCCESS**

---

## 1. Execution & Budget Summary
- **Total HTTP Requests:** `5` / `43` max (`1` OAuth2 auth, `2` OData catalogue searches, `2` Sentinel Hub Processing API downloads)
- **Authentication Outcome:** `HTTP 200` (OAuth2 `client_credentials` via `identity.dataspace.copernicus.eu`; DNS resolved all 3 Copernicus hosts cleanly)
- **Total Downloaded Bytes:** `3,014,715` bytes (`2.8751 MB`) / `10 MB` pilot cap
- **Existing Project Files Modified:** `0` (standalone script `phase_f_acquire.py`; `satellite_service.py`, `.env`, checkpoints, normalization, DB, and prior reports untouched)

## 2. Selected Observations & Validation
Both scenes were clipped directly via the Sentinel Hub Processing API (`512 × 512`, `EPSG:4326`, exact bounds `[76.478667, 11.478667, 76.521333, 11.521333]`, covering both `LOSS-0008` and `LOSS-0526`) with 5 `uint16` bands (`B04, B03, B02, B08` scaled by `10000` + `SCL`):

| Year | Product ID / Name | Acquisition Date (UTC) | Bytes | SHA-256 | SCL Summary (`262,144` px) |
| --- | --- | --- | --- | --- | --- |
| `2020` | `S2A_MSIL2A_20200122T052111_N0500_R062_T43PFN_20230427T224705.SAFE` (`e640a269-a31a-45f2-be2c-aa87f7e6e265`) | `2020-01-22T05:21:11.024000Z` | `1,497,035` | `491d567aa237c19bde9863e1e9d10e27a73f112403dfe1c58fcf9f2a6f91c241` | `SCL 4 (Veg): 238,482`, `SCL 5 (Non-veg): 21,254`, `SCL 2 (Dark): 2,396`, `SCL 7 (Uncl): 12` (**0 cloud/shadow**) |
| `2021` | `S2A_MSIL2A_20210202T051031_N0500_R019_T43PFN_20230530T012000.SAFE` (`2c1ad337-b724-43f4-b042-221ed2e9509b`) | `2021-02-02T05:10:31.024000Z` | `1,517,680` | `d63a1e26c813155a18b19a49e4ea599df9ac600e6336e36fd094a86a6637f11e` | `SCL 4 (Veg): 240,893`, `SCL 5 (Non-veg): 20,005`, `SCL 2 (Dark): 1,240`, `SCL 7 (Uncl): 6` (**0 cloud/shadow**) |

## 3. Deliverables Generated
- `phase_f_execution_report.md`
- `connectivity_test.json`
- `authentication_assessment.json`
- `catalogue_search_results.json`
- `selected_observations.json`
- `download_manifest.json`
- `data_validation_report.json`
- `request_budget_audit.json`
- `storage_audit.json`
- `s2_l2a_2020_20200122_rgbnir_scl.tif`
- `s2_l2a_2021_20210202_rgbnir_scl.tif`

## 4. Next Action
Phase F (2-scene pilot) is complete. Waiting for user review before proceeding to **Phase G** (SCL-masked U-Net inference and temporal comparison on these two dated L2A scenes, or expanding to 2022–2026).
