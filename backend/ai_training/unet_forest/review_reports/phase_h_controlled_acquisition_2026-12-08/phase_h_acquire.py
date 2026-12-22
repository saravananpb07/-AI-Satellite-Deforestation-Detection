"""Standalone Phase H Controlled Multi-Year Acquisition (1 scene/year: 2022, 2025, 2026)."""

import hashlib
import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path

import httpx
import numpy as np
import rasterio

BACKEND_ROOT = Path(__file__).resolve().parents[4]
OUT_DIR = Path(__file__).resolve().parent
AOI_BBOX = [76.47866666666667, 11.478666666666665, 76.52133333333333, 11.523666666666667]
WIDTH, HEIGHT = 512, 540
MAX_HTTP_REQUESTS = 38
MAX_TOTAL_BYTES = 49414085

TOKEN_URL = "https://identity.dataspace.copernicus.eu/auth/realms/CDSE/protocol/openid-connect/token"
CATALOGUE_URL = "https://catalogue.dataspace.copernicus.eu/odata/v1/Products"
PROCESSING_URL = "https://sh.dataspace.copernicus.eu/api/v1/process"

EVALSCRIPT = """//VERSION=3
function setup() {
  return {
    input: ["B04", "B03", "B02", "B08", "SCL", "dataMask"],
    output: { bands: 5, sampleType: "UINT16" }
  };
}
function evaluatePixel(sample) {
  if (sample.dataMask === 0) {
    return [0, 0, 0, 0, 0];
  }
  return [
    Math.round(sample.B04 * 10000),
    Math.round(sample.B03 * 10000),
    Math.round(sample.B02 * 10000),
    Math.round(sample.B08 * 10000),
    Math.round(sample.SCL)
  ];
}
"""


def load_creds() -> tuple[str, str]:
    env_path = BACKEND_ROOT / ".env"
    vals = {}
    if env_path.is_file():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if s and not s.startswith("#") and "=" in s:
                k, v = s.split("=", 1)
                vals[k.strip()] = v.strip()
    return (
        vals.get("COPERNICUS_CLIENT_ID", "") or os.environ.get("COPERNICUS_CLIENT_ID", ""),
        vals.get("COPERNICUS_CLIENT_SECRET", "") or os.environ.get("COPERNICUS_CLIENT_SECRET", ""),
    )


def main() -> None:
    cid, csec = load_creds()
    req_count = 0
    req_log = []

    def log_req(kind: str, status: int | None):
        nonlocal req_count
        req_count += 1
        req_log.append({"seq": req_count, "kind": kind, "status": status})
        if req_count >= MAX_HTTP_REQUESTS:
            raise RuntimeError(f"HTTP request budget limit reached ({MAX_HTTP_REQUESTS})")

    transport = httpx.HTTPTransport(local_address="0.0.0.0")
    timeout = httpx.Timeout(connect=15.0, read=60.0, write=15.0, pool=15.0)

    with httpx.Client(timeout=timeout, transport=transport) as client:
        auth_resp = client.post(
            TOKEN_URL,
            data={"grant_type": "client_credentials", "client_id": cid, "client_secret": csec},
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        log_req("auth", auth_resp.status_code)
        if auth_resp.status_code != 200:
            raise RuntimeError(f"Auth failed with HTTP {auth_resp.status_code}")
        token = auth_resp.json()["access_token"]

        poly_wkt = (
            f"POLYGON(({AOI_BBOX[0]} {AOI_BBOX[1]}, {AOI_BBOX[2]} {AOI_BBOX[1]}, "
            f"{AOI_BBOX[2]} {AOI_BBOX[3]}, {AOI_BBOX[0]} {AOI_BBOX[3]}, {AOI_BBOX[0]} {AOI_BBOX[1]}))"
        )
        selected = {}
        catalogue_summary = {}
        for year in (2022, 2025, 2026):
            flt = (
                "Collection/Name eq 'SENTINEL-2' and "
                "Attributes/OData.CSC.StringAttribute/any(att:att/Name eq 'productType' and att/OData.CSC.StringAttribute/Value eq 'S2MSI2A') and "
                f"OData.CSC.Intersects(area=geography'SRID=4326;{poly_wkt}') and "
                f"ContentDate/Start ge {year}-01-01T00:00:00.000Z and ContentDate/Start le {year}-03-31T23:59:59.000Z and "
                "Attributes/OData.CSC.DoubleAttribute/any(att:att/Name eq 'cloudCover' and att/OData.CSC.DoubleAttribute/Value le 15.0)"
            )
            r = client.get(
                CATALOGUE_URL,
                params={"$filter": flt, "$top": 5, "$orderby": "ContentDate/Start asc", "$expand": "Attributes"},
                headers={"Authorization": f"Bearer {token}"},
            )
            log_req(f"catalogue_{year}", r.status_code)
            if r.status_code != 200:
                catalogue_summary[str(year)] = {"error": f"HTTP {r.status_code}"}
                continue
            items = []
            for p in r.json().get("value", []):
                cc = next((a.get("Value") for a in p.get("Attributes", []) if a.get("Name") == "cloudCover"), None)
                items.append({
                    "id": p.get("Id"),
                    "name": p.get("Name"),
                    "acquisition_date": p.get("ContentDate", {}).get("Start"),
                    "cloud_cover": cc,
                })
            catalogue_summary[str(year)] = {"count": len(items), "candidates": items}
            if items:
                selected[str(year)] = min(items, key=lambda x: (x["cloud_cover"] if x["cloud_cover"] is not None else 999.0))

        total_bytes = 0
        scenes = {}
        for year in ("2022", "2025", "2026"):
            if year not in selected:
                scenes[year] = {"status": "no_suitable_scene_found"}
                continue
            obs = selected[year]
            acq_dt = datetime.fromisoformat(obs["acquisition_date"].replace("Z", "+00:00"))
            req_body = {
                "input": {
                    "bounds": {"bbox": AOI_BBOX, "properties": {"crs": "http://www.opengis.net/def/crs/EPSG/0/4326"}},
                    "data": [{
                        "type": "sentinel-2-l2a",
                        "dataFilter": {
                            "timeRange": {
                                "from": acq_dt.strftime("%Y-%m-%dT00:00:00Z"),
                                "to": acq_dt.strftime("%Y-%m-%dT23:59:59Z"),
                            },
                            "mosaickingOrder": "leastCC",
                        },
                    }],
                },
                "output": {
                    "width": WIDTH,
                    "height": HEIGHT,
                    "responses": [{"identifier": "default", "format": {"type": "image/tiff"}}],
                },
                "evalscript": EVALSCRIPT,
            }
            tmp_path = OUT_DIR / f"s2_l2a_{year}_{acq_dt.strftime('%Y%m%d')}.tif.tmp"
            final_path = OUT_DIR / f"s2_l2a_{year}_{acq_dt.strftime('%Y%m%d')}_rgbnir_scl.tif"

            with client.stream("POST", PROCESSING_URL, json=req_body, headers={"Authorization": f"Bearer {token}", "Accept": "image/tiff"}) as resp:
                log_req(f"download_{year}", resp.status_code)
                if resp.status_code != 200:
                    scenes[year] = {"status": "download_failed", "http_status": resp.status_code}
                    continue
                obs_bytes = 0
                with open(tmp_path, "wb") as f:
                    for chunk in resp.iter_bytes(chunk_size=65536):
                        obs_bytes += len(chunk)
                        if total_bytes + obs_bytes > MAX_TOTAL_BYTES:
                            f.close()
                            tmp_path.unlink(missing_ok=True)
                            raise RuntimeError("Byte budget exceeded")
                        f.write(chunk)
                total_bytes += obs_bytes

            sha = hashlib.sha256(tmp_path.read_bytes()).hexdigest()
            with rasterio.open(tmp_path) as src:
                arr = src.read()
                u_scl, c_scl = np.unique(arr[4], return_counts=True)
                scl_dist = {int(k): int(v) for k, v in zip(u_scl, c_scl)}
                valid_px = int((np.all(arr[:4] > 0, axis=0) & np.isin(arr[4], [4, 5, 6])).sum())
                cloud_shadow_px = int(np.isin(arr[4], [3, 8, 9, 10]).sum())
                info = {
                    "status": "validated",
                    "path": str(final_path),
                    "product_id": obs["id"],
                    "product_name": obs["name"],
                    "acquisition_date": obs["acquisition_date"],
                    "catalogue_cloud_cover": obs["cloud_cover"],
                    "bytes": obs_bytes,
                    "sha256": sha,
                    "crs": str(src.crs),
                    "width": src.width,
                    "height": src.height,
                    "count": src.count,
                    "dtypes": list(src.dtypes),
                    "bounds": list(src.bounds),
                    "res": list(src.res),
                    "scl_distribution": scl_dist,
                    "strict_clear_pixels": valid_px,
                    "strict_clear_pct": round(valid_px / (WIDTH * HEIGHT) * 100.0, 2),
                    "cloud_shadow_pixels": cloud_shadow_px,
                }
            if info["width"] == WIDTH and info["height"] == HEIGHT and info["count"] == 5:
                tmp_path.replace(final_path)
            else:
                tmp_path.unlink(missing_ok=True)
                info["status"] = "validation_failed"
            scenes[year] = info

    manifest = {
        "acquired_at_utc": datetime.now(timezone.utc).isoformat(),
        "aoi_bbox_epsg4326": AOI_BBOX,
        "grid": {"width": WIDTH, "height": HEIGHT, "bands": ["B04", "B03", "B02", "B08", "SCL"]},
        "budget": {
            "http_requests_used": req_count,
            "http_requests_remaining": MAX_HTTP_REQUESTS - req_count,
            "bytes_downloaded": total_bytes,
            "bytes_remaining": MAX_TOTAL_BYTES - total_bytes,
            "scenes_acquired": sum(1 for s in scenes.values() if s.get("status") == "validated"),
            "scenes_remaining": 8 - sum(1 for s in scenes.values() if s.get("status") == "validated"),
            "free_gb_on_d": round(shutil.disk_usage("D:\\").free / (1024**3), 2),
        },
        "catalogue_summary": catalogue_summary,
        "scenes": scenes,
        "request_log": req_log,
    }
    (OUT_DIR / "phase_h_acquisition_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("PHASE_H_ACQ_DONE")
    print(json.dumps({"budget": manifest["budget"], "scenes": scenes}, indent=2))


if __name__ == "__main__":
    main()
