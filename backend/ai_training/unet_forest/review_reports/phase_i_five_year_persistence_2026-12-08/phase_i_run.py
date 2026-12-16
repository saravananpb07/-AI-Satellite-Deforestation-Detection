"""Phase I — Five-Year Forest Persistence Analysis (2020, 2021, 2022, 2025, 2026)."""

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

import cv2
import numpy as np
import rasterio
from rasterio.warp import transform as warp_transform
from PIL import Image
import torch

from ai_training.unet_forest.model import ResNet34UNet
from ai_training.unet_forest.normalization import load_normalization, normalize_image

UNET = Path("ai_training/unet_forest").resolve()
PHASE_F_MANIFEST = json.loads((UNET / "review_reports/phase_f_controlled_acquisition_2026-12-06/download_manifest.json").read_text(encoding="utf-8"))
PHASE_H_MANIFEST = json.loads((UNET / "review_reports/phase_h_controlled_acquisition_2026-12-08/phase_h_acquisition_manifest.json").read_text(encoding="utf-8"))
PHASE_B_DIR = UNET / "review_reports/temporal_change_detection_2020_2021_2026-12-06_213555"
CKPT_PATH = UNET / "runs/resnet34_unet_2021_spatial_v2/best.pt"
NORM_PATH = UNET / "normalization.json"

OUT_DIR = UNET / "review_reports/phase_i_five_year_persistence_2026-12-08"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Authoritative 148-pixel LOSS-0008 mask on 512x512 common footprint
gj = json.loads((PHASE_B_DIR / "change_regions.geojson").read_text(encoding="utf-8"))
loss_feat = next(f for f in gj["features"] if f["properties"]["region_id"] == "LOSS-0008")
bb = loss_feat["properties"]["raster_bbox"]
with rasterio.open(PHASE_B_DIR / "geotiff_outputs/potential_forest_loss_mask.tif") as pl_src:
    prev_loss = pl_src.read(1)
_, prev_labels, _, _ = cv2.connectedComponentsWithStats((prev_loss == 1).astype(np.uint8), connectivity=8)
sub = prev_labels[bb["row_min"] - 5744 : bb["row_max"] - 5744, bb["col_min"] - 5744 : bb["col_max"] - 5744]
vals, cnts = np.unique(sub[sub > 0], return_counts=True)
loss_mask_512 = (prev_labels == int(vals[np.argmax(cnts)]))
assert int(loss_mask_512.sum()) == 148

# Gather exact paths & checksums from manifests
obs_specs = []
for f in PHASE_F_MANIFEST["files"]:
    obs_specs.append({"year": f["year"], "path": Path(f["path"]), "manifest_sha256": f["sha256"], "grid_type": "512x512"})
for yr in ("2022", "2025", "2026"):
    s = PHASE_H_MANIFEST["scenes"][yr]
    obs_specs.append({"year": yr, "path": Path(s["path"]), "manifest_sha256": s["sha256"], "grid_type": "512x540", "date": s["acquisition_date"]})

# Load model & frozen normalization
norm_cfg = load_normalization(NORM_PATH)
device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
ckpt = torch.load(CKPT_PATH, map_location=device, weights_only=False)
model = ResNet34UNet(pretrained=False).to(device)
model.load_state_dict(ckpt["model_state"], strict=True)
model.eval()

def run_tile(dn4: np.ndarray, valid2d: np.ndarray) -> np.ndarray:
    nt = normalize_image(dn4, valid2d.astype(np.uint8), norm_cfg)
    t = torch.from_numpy(nt).unsqueeze(0).to(device)
    with torch.inference_mode():
        return torch.sigmoid(model(t))[0, 0].cpu().numpy()

yearly_results = {}
common_probs = {}
common_masks = {}
common_valids = {}
common_ndvis = {}
common_scls = {}
common_rgbs = {}
tf_512 = None
bounds_512 = None

for spec in obs_specs:
    yr = spec["year"]
    p = spec["path"]
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    assert sha == spec["manifest_sha256"], f"SHA mismatch for {yr}"

    with rasterio.open(p) as src:
        arr = src.read()
        tf = src.transform
        bnds = list(src.bounds)
        if spec["grid_type"] == "512x512":
            tf_512 = tf
            bounds_512 = bnds

    H, W = arr.shape[1], arr.shape[2]
    scl = arr[4]
    dn_ok = np.all(arr[:4] > 0, axis=0)
    strict_valid = dn_ok & np.isin(scl, [4, 5, 6])

    if (H, W) == (512, 512):
        prob_full = np.zeros((512, 512), dtype=np.float32)
        for r0 in (0, 256):
            for c0 in (0, 256):
                prob_full[r0:r0+256, c0:c0+256] = run_tile(arr[:4, r0:r0+256, c0:c0+256], strict_valid[r0:r0+256, c0:c0+256])
        row_offset = 0
    else:
        # Phase H2.1 validated 6-tile Strategy B stitching (rows 0..141 north tiles, 142..539 base tiles)
        assert (H, W) == (540, 512)
        assert abs(bnds[0] - bounds_512[0]) < 1e-9 and abs(bnds[1] - bounds_512[1]) < 1e-9 and abs(bnds[2] - bounds_512[2]) < 1e-9
        prob_full = np.zeros((540, 512), dtype=np.float32)
        for c0 in (0, 256):
            n_tile = run_tile(arr[:4, 0:256, c0:c0+256], strict_valid[0:256, c0:c0+256])
            b_top = run_tile(arr[:4, 28:284, c0:c0+256], strict_valid[28:284, c0:c0+256])
            b_bot = run_tile(arr[:4, 284:540, c0:c0+256], strict_valid[284:540, c0:c0+256])
            prob_full[0:142, c0:c0+256] = n_tile[0:142, :]
            prob_full[142:284, c0:c0+256] = b_top[114:256, :]
            prob_full[284:540, c0:c0+256] = b_bot
        row_offset = 28

    # Extract exact 512x512 common footprint
    prob_c = prob_full[row_offset:row_offset+512, :]
    valid_c = strict_valid[row_offset:row_offset+512, :]
    scl_c = scl[row_offset:row_offset+512, :]
    dn_c = arr[:4, row_offset:row_offset+512, :]
    refl_c = dn_c.astype(np.float32) * 0.0001
    ndvi_c = (refl_c[3] - refl_c[0]) / np.maximum(refl_c[3] + refl_c[0], 1e-6)
    mask_c = np.where(valid_c, (prob_c >= 0.5).astype(np.uint8), 255).astype(np.uint8)

    common_probs[yr] = prob_c
    common_masks[yr] = mask_c
    common_valids[yr] = valid_c
    common_ndvis[yr] = ndvi_c
    common_scls[yr] = scl_c
    common_rgbs[yr] = np.transpose(np.clip(refl_c[:3] * 2.5 * 255.0, 0, 255).astype(np.uint8), (1, 2, 0))

    # Candidate LOSS-0008 metrics
    cand_valid = loss_mask_512 & valid_c
    n_cand_valid = int(cand_valid.sum())
    cand_scl_counts = {int(k): int(v) for k, v in zip(*np.unique(scl_c[loss_mask_512], return_counts=True))}
    cand_forest = int((mask_c[cand_valid] == 1).sum()) if n_cand_valid else 0

    yearly_results[yr] = {
        "input_path": str(p),
        "input_sha256": sha,
        "grid": f"{W}x{H}",
        "study_area_valid_px": int(valid_c.sum()),
        "study_area_forest_pct": round(float((mask_c[valid_c] == 1).mean() * 100.0), 2),
        "loss_0008": {
            "total_px": 148,
            "scl_valid_px": n_cand_valid,
            "scl_valid_pct": round(n_cand_valid / 148.0 * 100.0, 2),
            "scl_nodata_0_overlap_px": int((scl_c[loss_mask_512] == 0).sum()),
            "scl_class_counts": cand_scl_counts,
            "mean_forest_prob": round(float(prob_c[cand_valid].mean()), 4) if n_cand_valid else None,
            "forest_px": cand_forest,
            "nonforest_px": n_cand_valid - cand_forest,
            "nonforest_pct": round((n_cand_valid - cand_forest) / max(n_cand_valid, 1) * 100.0, 2),
            "mean_ndvi": round(float(ndvi_c[cand_valid].mean()), 4) if n_cand_valid else None,
        },
    }

# Multi-year intersection & persistence across all 5 years
all5_valid = common_valids["2020"] & common_valids["2021"] & common_valids["2022"] & common_valids["2025"] & common_valids["2026"]
cand_all5_valid = loss_mask_512 & all5_valid
valid_count_map = sum(common_valids[yr].astype(np.uint8) for yr in ("2020", "2021", "2022", "2025", "2026"))

# Persistent non-forest: Forest in 2020 AND Non-Forest in 2021, 2022, 2025, 2026
pers_loss = cand_all5_valid & (common_masks["2020"] == 1) & (common_masks["2021"] == 0) & (common_masks["2022"] == 0) & (common_masks["2025"] == 0) & (common_masks["2026"] == 0)
recov_2022_plus = cand_all5_valid & (common_masks["2020"] == 1) & (common_masks["2021"] == 0) & ((common_masks["2022"] == 1) | (common_masks["2025"] == 1) | (common_masks["2026"] == 1))

xs_utm, ys_utm = warp_transform("EPSG:4326", "EPSG:32643", [bounds_512[0], bounds_512[2], bounds_512[0], bounds_512[2]], [bounds_512[3], bounds_512[3], bounds_512[1], bounds_512[1]])
px_ha = ((((xs_utm[1] - xs_utm[0]) + (xs_utm[3] - xs_utm[2])) / 2.0 * ((ys_utm[0] - ys_utm[2]) + (ys_utm[1] - ys_utm[3])) / 2.0) / (512.0 * 512.0)) / 10_000.0

# Save key GeoTIFFs + 5-year candidate strip PNG
def save_tif(name, arr, dtype, nodata):
    p = OUT_DIR / name
    with rasterio.open(p, "w", driver="GTiff", height=512, width=512, count=1, dtype=dtype, crs="EPSG:4326", transform=tf_512, nodata=nodata) as dst:
        dst.write(arr, 1)
    return {"path": str(p), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}

outputs = {
    "valid_obs_count_map": save_tif("loss_0008_valid_obs_count_5yr.tif", valid_count_map, "uint8", 255),
    "persistent_loss_mask": save_tif("loss_0008_persistent_loss_5yr.tif", np.where(all5_valid, pers_loss.astype(np.uint8), 255).astype(np.uint8), "uint8", 255),
}

# 5-year visual strip around LOSS-0008 (rows 0..64, cols 400..480)
r0, r1, c0, c1 = 0, 64, 400, 480
strip = Image.new("RGB", ((c1 - c0) * 4 * 5, (r1 - r0) * 4))
contours, _ = cv2.findContours(loss_mask_512[r0:r1, c0:c1].astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
for idx, yr in enumerate(("2020", "2021", "2022", "2025", "2026")):
    crop = np.ascontiguousarray(common_rgbs[yr][r0:r1, c0:c1].copy())
    cv2.drawContours(crop, contours, -1, (250, 204, 21), 1)
    im = Image.fromarray(crop).resize(((c1 - c0) * 4, (r1 - r0) * 4), Image.Resampling.NEAREST)
    strip.paste(im, (idx * (c1 - c0) * 4, 0))
strip_path = OUT_DIR / "loss_0008_5yr_rgb_strip.png"
strip.save(strip_path)
outputs["rgb_strip_png"] = {"path": str(strip_path), "sha256": hashlib.sha256(strip_path.read_bytes()).hexdigest()}

persistence_summary = {
    "loss_0008_all5_valid_px": int(cand_all5_valid.sum()),
    "persistent_nonforest_2021_to_2026_px": int(pers_loss.sum()),
    "persistent_nonforest_ha": round(int(pers_loss.sum()) * px_ha, 4),
    "persistent_pct_of_148px": round(int(pers_loss.sum()) / 148.0 * 100.0, 2),
    "recovered_after_2021_px": int(recov_2022_plus.sum()),
    "year_to_year_nonforest_counts": {yr: yearly_results[yr]["loss_0008"]["nonforest_px"] for yr in ("2020", "2021", "2022", "2025", "2026")},
}

final_json = {
    "evaluated_at_utc": datetime.now(timezone.utc).isoformat(),
    "device": str(device),
    "checkpoint": {"path": str(CKPT_PATH), "sha256": hashlib.sha256(CKPT_PATH.read_bytes()).hexdigest()},
    "normalization_sha256": hashlib.sha256(NORM_PATH.read_bytes()).hexdigest(),
    "yearly_results": yearly_results,
    "persistence_summary": persistence_summary,
    "outputs": outputs,
}
(OUT_DIR / "phase_i_temporal_results.json").write_text(json.dumps(final_json, indent=2), encoding="utf-8")
print("PHASE_I_DONE")
print(json.dumps({"yearly": {y: yearly_results[y]["loss_0008"] for y in yearly_results}, "persistence": persistence_summary}, indent=2))
