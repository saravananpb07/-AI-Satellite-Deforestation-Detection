"""Phase G2 - Independent Temporal Results Audit (read-only verification)."""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np
import rasterio
from rasterio.warp import transform_geom
from shapely.geometry import box, shape
from PIL import Image, ImageDraw

UNET_ROOT = Path(__file__).resolve().parents[2]
PHASE_F_DIR = UNET_ROOT / "review_reports" / "phase_f_controlled_acquisition_2026-12-06"
PHASE_G_DIR = UNET_ROOT / "review_reports" / "phase_g_temporal_reevaluation_2026-12-06"
PHASE_B_DIR = UNET_ROOT / "review_reports" / "temporal_change_detection_2020_2021_2026-12-06_213555"
CKPT_PATH = UNET_ROOT / "runs" / "resnet34_unet_2021_spatial_v2" / "best.pt"
NORM_PATH = UNET_ROOT / "normalization.json"

OUT_DIR = Path(__file__).resolve().parent
VIS_DIR = OUT_DIR / "visualizations"
VIS_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    # ── Verification A: Input Integrity ───────────────────────────────────────
    manifest = json.loads((PHASE_F_DIR / "download_manifest.json").read_text(encoding="utf-8"))
    manifest_by_year = {f["year"]: f for f in manifest["files"]}
    p20 = Path(manifest_by_year["2020"]["path"])
    p21 = Path(manifest_by_year["2021"]["path"])

    input_audit = {"audited_at_utc": datetime.now(timezone.utc).isoformat(), "files": {}}
    with rasterio.open(p20) as s20, rasterio.open(p21) as s21:
        arr20 = s20.read()
        arr21 = s21.read()
        tf20, tf21 = s20.transform, s21.transform
        b20, b21 = list(s20.bounds), list(s21.bounds)
        for yr, p, s in (("2020", p20, s20), ("2021", p21, s21)):
            sha = hashlib.sha256(p.read_bytes()).hexdigest()
            input_audit["files"][yr] = {
                "path": str(p),
                "exists": p.is_file(),
                "sha256": sha,
                "matches_phase_f_manifest": sha == manifest_by_year[yr]["sha256"],
                "width": s.width, "height": s.height, "count": s.count,
                "dtypes": list(s.dtypes), "crs": str(s.crs),
                "transform": list(s.transform)[:6], "bounds": list(s.bounds),
                "res": list(s.res),
            }
        input_audit["identical_grid_2020_2021"] = (
            s20.crs == s21.crs and tf20 == tf21 and b20 == b21 and s20.shape == s21.shape
        )

    phase_g_val = json.loads((PHASE_G_DIR / "input_metadata_validation.json").read_text(encoding="utf-8"))
    input_audit["matches_phase_g_hashes"] = (
        input_audit["files"]["2020"]["sha256"] == phase_g_val["2020-01-22"]["sha256"]
        and input_audit["files"]["2021"]["sha256"] == phase_g_val["2021-02-02"]["sha256"]
        and hashlib.sha256(CKPT_PATH.read_bytes()).hexdigest() == phase_g_val["checkpoint_sha256"]
        and hashlib.sha256(NORM_PATH.read_bytes()).hexdigest() == phase_g_val["normalization_sha256"]
    )
    (OUT_DIR / "input_integrity_audit.json").write_text(json.dumps(input_audit, indent=2), encoding="utf-8")

    # ── Verification B: SCL & Quality Mask ────────────────────────────────────
    g_tif = PHASE_G_DIR / "geotiff_outputs"
    with rasterio.open(g_tif / "scl_quality_mask_2020.tif") as q20s, \
         rasterio.open(g_tif / "scl_quality_mask_2021.tif") as q21s:
        qm20_g = q20s.read(1)
        qm21_g = q21s.read(1)

    recalc_q20 = np.all(arr20[:4] > 0, axis=0) & np.isin(arr20[4], [4, 5, 6])
    recalc_q21 = np.all(arr21[:4] > 0, axis=0) & np.isin(arr21[4], [4, 5, 6])
    common_valid = recalc_q20 & recalc_q21
    only_2020 = recalc_q20 & (~recalc_q21)
    only_2021 = (~recalc_q20) & recalc_q21
    invalid_both = (~recalc_q20) & (~recalc_q21)

    scl_audit = {
        "total_pixels": int(arr20[4].size),
        "valid_2020": int(recalc_q20.sum()),
        "valid_2021": int(recalc_q21.sum()),
        "excluded_2020": int((~recalc_q20).sum()),
        "excluded_2021": int((~recalc_q21).sum()),
        "common_valid_intersection": int(common_valid.sum()),
        "valid_only_2020": int(only_2020.sum()),
        "valid_only_2021": int(only_2021.sum()),
        "invalid_both": int(invalid_both.sum()),
        "matches_phase_g_qmask_2020": bool(np.array_equal(recalc_q20.astype(np.uint8), qm20_g)),
        "matches_phase_g_qmask_2021": bool(np.array_equal(recalc_q21.astype(np.uint8), qm21_g)),
        "scl_2020_counts": {int(k): int(v) for k, v in zip(*np.unique(arr20[4], return_counts=True))},
        "scl_2021_counts": {int(k): int(v) for k, v in zip(*np.unique(arr21[4], return_counts=True))},
    }
    (OUT_DIR / "scl_mask_independent_audit.json").write_text(json.dumps(scl_audit, indent=2), encoding="utf-8")

    # ── Verification C: Temporal Metrics & Area Calculation ───────────────────
    with rasterio.open(g_tif / "forest_mask_2020_01_22.tif") as fm20s, \
         rasterio.open(g_tif / "forest_mask_2021_02_02.tif") as fm21s, \
         rasterio.open(g_tif / "prob_2020_01_22.tif") as pr20s, \
         rasterio.open(g_tif / "prob_2021_02_02.tif") as pr21s, \
         rasterio.open(g_tif / "temporal_change_scl_filtered.tif") as chgs:
        fm20 = fm20s.read(1)
        fm21 = fm21s.read(1)
        pr20 = pr20s.read(1)
        pr21 = pr21s.read(1)
        chg_g = chgs.read(1)

    # Check threshold consistency (0.5)
    thr_ok_20 = bool(np.array_equal(fm20[recalc_q20], (pr20[recalc_q20] >= 0.5).astype(np.uint8)))
    thr_ok_21 = bool(np.array_equal(fm21[recalc_q21], (pr21[recalc_q21] >= 0.5).astype(np.uint8)))

    f20_indiv = int((fm20[recalc_q20] == 1).sum())
    f21_indiv = int((fm21[recalc_q21] == 1).sum())

    f20_c = common_valid & (fm20 == 1)
    f21_c = common_valid & (fm21 == 1)
    ff = int((f20_c & f21_c).sum())
    fn = int((f20_c & (~f21_c)).sum())
    nf = int(((~f20_c) & f21_c).sum())
    nn = int(((~f20_c) & (~f21_c) & common_valid).sum())
    assert ff + fn + nf + nn == int(common_valid.sum())

    # Projected area via Shapely Polygon in EPSG:32643
    window_poly_utm = shape(transform_geom("EPSG:4326", "EPSG:32643", box(*b20).__geo_interface__))
    px_m2_shapely = window_poly_utm.area / (512.0 * 512.0)
    px_ha_shapely = px_m2_shapely / 10_000.0

    reported_temp = json.loads((PHASE_G_DIR / "temporal_comparison_metrics.json").read_text(encoding="utf-8"))
    temp_audit = {
        "individual_date_2020": {"valid_px": int(recalc_q20.sum()), "forest_px": f20_indiv, "forest_pct": round(f20_indiv / int(recalc_q20.sum()) * 100.0, 2)},
        "individual_date_2021": {"valid_px": int(recalc_q21.sum()), "forest_px": f21_indiv, "forest_pct": round(f21_indiv / int(recalc_q21.sum()) * 100.0, 2)},
        "common_intersection": {
            "common_valid_px": int(common_valid.sum()),
            "forest_2020_px": ff + fn, "forest_2020_pct": round((ff + fn) / int(common_valid.sum()) * 100.0, 2),
            "forest_2021_px": ff + nf, "forest_2021_pct": round((ff + nf) / int(common_valid.sum()) * 100.0, 2),
            "transition_matrix": {"forest_to_forest": ff, "forest_to_nonforest": fn, "nonforest_to_forest": nf, "nonforest_to_nonforest": nn},
            "net_loss_px": fn - nf,
            "matches_phase_g_chg_raster": bool(
                ff == int((chg_g == 1).sum()) and fn == int((chg_g == 2).sum())
                and nf == int((chg_g == 3).sum()) and nn == int((chg_g == 4).sum())
            ),
            "threshold_05_consistent": thr_ok_20 and thr_ok_21,
        },
    }
    (OUT_DIR / "temporal_metrics_independent_audit.json").write_text(json.dumps(temp_audit, indent=2), encoding="utf-8")

    area_audit = {
        "projected_crs": "EPSG:32643",
        "phase_g_pixel_area_m2": reported_temp["pixel_area_m2"],
        "independent_shapely_pixel_area_m2": round(px_m2_shapely, 4),
        "phase_g_loss_ha": reported_temp["potential_forest_loss_ha"],
        "independent_loss_ha": round(fn * px_ha_shapely, 4),
        "phase_g_gain_ha": reported_temp["potential_forest_gain_ha"],
        "independent_gain_ha": round(nf * px_ha_shapely, 4),
        "phase_g_net_ha": reported_temp["net_forest_cover_change_ha"],
        "independent_net_ha": round((nf - fn) * px_ha_shapely, 4),
        "diff_loss_ha": round(abs(reported_temp["potential_forest_loss_ha"] - fn * px_ha_shapely), 6),
    }
    (OUT_DIR / "area_calculation_audit.json").write_text(json.dumps(area_audit, indent=2), encoding="utf-8")

    # ── Verification D check: Swapped-prediction sanity check (NDVI vs Prob) ──
    r20 = arr20[:4].astype(np.float32) * 0.0001
    r21 = arr21[:4].astype(np.float32) * 0.0001
    ndvi20 = (r20[3] - r20[0]) / np.maximum(r20[3] + r20[0], 1e-6)
    ndvi21 = (r21[3] - r21[0]) / np.maximum(r21[3] + r21[0], 1e-6)
    corr_20_20 = float(np.corrcoef(pr20[common_valid], ndvi20[common_valid])[0, 1])
    corr_21_21 = float(np.corrcoef(pr21[common_valid], ndvi21[common_valid])[0, 1])
    corr_20_21 = float(np.corrcoef(pr20[common_valid], ndvi21[common_valid])[0, 1])

    # ── Verification E & F: LOSS-0008 and LOSS-0526 ───────────────────────────
    gj = json.loads((PHASE_B_DIR / "change_regions.geojson").read_text(encoding="utf-8"))
    with rasterio.open(PHASE_B_DIR / "geotiff_outputs" / "potential_forest_loss_mask.tif") as pl_src:
        prev_loss = pl_src.read(1)
    _, prev_labels, _, _ = cv2.connectedComponentsWithStats((prev_loss == 1).astype(np.uint8), connectivity=8)

    cand_masks = {}
    for rid, out_name in (("LOSS-0008", "loss_0008_independent_assessment.json"), ("LOSS-0526", "loss_0526_independent_assessment.json")):
        feat = next(f for f in gj["features"] if f["properties"]["region_id"] == rid)
        props = feat["properties"]
        bb = props["raster_bbox"]
        r0, c0 = bb["row_min"] - 5744, bb["col_min"] - 5744
        r1, c1 = bb["row_max"] - 5744, bb["col_max"] - 5744
        sub = prev_labels[r0:r1, c0:c1]
        vals, cnts = np.unique(sub[sub > 0], return_counts=True)
        reg_mask = (prev_labels == int(vals[np.argmax(cnts)]))
        cand_masks[rid] = (reg_mask, (r0, c0, r1, c1))

        reg_valid = reg_mask & common_valid
        n_orig = int(reg_mask.sum())
        n_val = int(reg_valid.sum())
        p20_m = float(pr20[reg_valid].mean())
        p21_m = float(pr21[reg_valid].mean())
        n20_m = float(ndvi20[reg_valid].mean())
        n21_m = float(ndvi21[reg_valid].mean())
        fn_reg = int((reg_valid & f20_c & (~f21_c)).sum())
        ff_reg = int((reg_valid & f20_c & f21_c).sum())
        scl_4_to_5 = int((reg_valid & (arr20[4] == 4) & (arr21[4] == 5)).sum())
        scl_4_to_4 = int((reg_valid & (arr20[4] == 4) & (arr21[4] == 4)).sum())

        # Spatial contiguity of transitioned pixels within candidate
        n_comp, _, comp_stats, _ = cv2.connectedComponentsWithStats((reg_valid & f20_c & (~f21_c)).astype(np.uint8), connectivity=8)
        largest_comp = int(comp_stats[1:, cv2.CC_STAT_AREA].max()) if n_comp > 1 else 0

        assess = {
            "region_id": rid,
            "original_pixels": n_orig,
            "original_area_ha": props["area_ha"],
            "valid_pixels_both_dates": n_val,
            "all_pixels_valid": n_val == n_orig,
            "mean_prob_2020": round(p20_m, 4),
            "mean_prob_2021": round(p21_m, 4),
            "prob_diff_2021_minus_2020": round(p21_m - p20_m, 4),
            "mean_ndvi_2020": round(n20_m, 4),
            "mean_ndvi_2021": round(n21_m, 4),
            "ndvi_diff_2021_minus_2020": round(n21_m - n20_m, 4),
            "forest_to_nonforest_px": fn_reg,
            "forest_to_nonforest_pct": round(fn_reg / n_val * 100.0, 2),
            "stable_forest_px": ff_reg,
            "scl_4_to_5_px": scl_4_to_5,
            "scl_4_to_4_px": scl_4_to_4,
            "loss_connected_components": max(0, n_comp - 1),
            "largest_contiguous_loss_px": largest_comp,
            "prob_ndvi_correlations_window": {"2020_vs_2020": round(corr_20_20, 4), "2021_vs_2021": round(corr_21_21, 4), "2020_vs_2021": round(corr_20_21, 4)},
        }
        (OUT_DIR / out_name).write_text(json.dumps(assess, indent=2), encoding="utf-8")

    # ── Verification H: 8 Audit Visualizations ────────────────────────────────
    def to_rgb(dn):
        a = np.clip(dn[:3].astype(np.float32) * 0.0001 * 2.5 * 255.0, 0, 255).astype(np.uint8)
        return np.transpose(a, (1, 2, 0))

    rgb20 = to_rgb(arr20)
    rgb21 = to_rgb(arr21)
    Image.fromarray(rgb20).save(VIS_DIR / "01_source_rgb_2020.png")
    Image.fromarray(rgb21).save(VIS_DIR / "02_source_rgb_2021.png")
    Image.fromarray(np.clip(np.where(recalc_q20, pr20, 0.0) * 255, 0, 255).astype(np.uint8)).save(VIS_DIR / "03_forest_prob_2020.png")
    Image.fromarray(np.clip(np.where(recalc_q21, pr21, 0.0) * 255, 0, 255).astype(np.uint8)).save(VIS_DIR / "04_forest_prob_2021.png")
    Image.fromarray((common_valid * 255).astype(np.uint8)).save(VIS_DIR / "05_common_valid_mask.png")

    trans_rgb = np.zeros((512, 512, 3), dtype=np.uint8)
    trans_rgb[f20_c & f21_c] = [22, 163, 74]
    trans_rgb[f20_c & (~f21_c)] = [239, 68, 68]
    trans_rgb[(~f20_c) & f21_c] = [56, 189, 248]
    trans_rgb[(~f20_c) & (~f21_c) & common_valid] = [30, 41, 59]
    trans_rgb[~common_valid] = [148, 163, 184]
    Image.fromarray(trans_rgb).save(VIS_DIR / "06_forest_transition_map.png")

    for rid, fname in (("LOSS-0008", "07_loss_0008_overlay.png"), ("LOSS-0526", "08_loss_0526_overlay.png")):
        reg_mask, (r0, c0, r1, c1) = cand_masks[rid]
        pr0, pc0 = max(0, r0 - 32), max(0, c0 - 32)
        pr1, pc1 = min(512, r1 + 32), min(512, c1 + 32)
        hp, wp = pr1 - pr0, pc1 - pc0
        # Draw boundary contours in yellow + loss pixels in red over 2021 RGB
        crop20 = Image.fromarray(rgb20[pr0:pr1, pc0:pc1]).resize((wp * 4, hp * 4), Image.Resampling.NEAREST)
        crop21_arr = np.ascontiguousarray(rgb21[pr0:pr1, pc0:pc1].copy())
        contours, _ = cv2.findContours(reg_mask[pr0:pr1, pc0:pc1].astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(crop21_arr, contours, -1, (250, 204, 21), 1)
        crop21 = Image.fromarray(crop21_arr).resize((wp * 4, hp * 4), Image.Resampling.NEAREST)
        ov_arr = np.ascontiguousarray((rgb21[pr0:pr1, pc0:pc1] * 0.45).astype(np.uint8))
        ov_arr[reg_mask[pr0:pr1, pc0:pc1] & f20_c[pr0:pr1, pc0:pc1] & (~f21_c[pr0:pr1, pc0:pc1])] = [239, 68, 68]
        cv2.drawContours(ov_arr, contours, -1, (250, 204, 21), 1)
        crop_ov = Image.fromarray(ov_arr).resize((wp * 4, hp * 4), Image.Resampling.NEAREST)
        panel = Image.new("RGB", (wp * 4 * 3, hp * 4))
        panel.paste(crop20, (0, 0))
        panel.paste(crop21, (wp * 4, 0))
        panel.paste(crop_ov, (wp * 8, 0))
        panel.save(VIS_DIR / fname)

    print("G2_AUDIT_OK")
    print("SCL:", json.dumps(scl_audit))
    print("TEMP:", json.dumps(temp_audit))
    print("AREA:", json.dumps(area_audit))
    print("CORR:", round(corr_20_20, 4), round(corr_21_21, 4), round(corr_20_21, 4))


if __name__ == "__main__":
    main()
