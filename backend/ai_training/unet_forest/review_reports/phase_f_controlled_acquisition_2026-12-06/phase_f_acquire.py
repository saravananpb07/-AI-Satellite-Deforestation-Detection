"""Standalone Phase F Controlled Satellite Data Acquisition (2-scene pilot)."""

import hashlib
import json
import os
import shutil
import socket
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx
import numpy as np
import rasterio

BACKEND_ROOT = Path(__file__).resolve().parents[4]
OUT_DIR = Path(__file__).resolve().parent
AOI_BBOX = [76.47866666666667, 11.478666666666665, 76.52133333333333, 11.521333333333333]
MAX_HTTP_REQUESTS = 43
MAX_TOTAL_BYTES = 10 * 1024 * 1024  # 10 MB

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


def load_env_credentials() -> tuple[str, str, dict]:
    env_path = BACKEND_ROOT / ".env"
    vals = {}
    if env_path.is_file():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if not s or s.startswith("#") or "=" not in s:
                continue
            k, v = s.split("=", 1)
            vals[k.strip()] = v.strip()
    cid = vals.get("COPERNICUS_CLIENT_ID", "") or os.environ.get("COPERNICUS_CLIENT_ID", "")
    csec = vals.get("COPERNICUS_CLIENT_SECRET", "") or os.environ.get("COPERNICUS_CLIENT_SECRET", "")
    presence = {
        "COPERNICUS_CLIENT_ID_present": bool(cid),
        "COPERNICUS_CLIENT_SECRET_present": bool(csec),
    }
    return cid, csec, presence


class RequestBudget:
    def __init__(self, max_requests: int):
        self.max_requests = max_requests
        self.count = 0
        self.log = []

    def record(self, kind: str, url: str, status_code: int | None, error: str | None = None):
        self.count += 1
        self.log.append({
            "seq": self.count,
            "kind": kind,
            "host": url.split("/")[2] if "://" in url else url,
            "status_code": status_code,
            "error": error,
        })
        if self.count >= self.max_requests:
            raise RuntimeError(f"Reached HTTP request limit ({self.max_requests})")


def check_dns(hosts: list[str]) -> dict:
    results = {}
    for host in hosts:
        try:
            infos = socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)
            ipv4 = sorted({info[4][0] for info in infos if info[0] == socket.AF_INET})
            ipv6 = sorted({info[4][0] for info in infos if info[0] == socket.AF_INET6})
            results[host] = {"resolved": True, "ipv4_count": len(ipv4), "ipv6_count": len(ipv6)}
        except Exception as exc:
            results[host] = {"resolved": False, "error": f"{type(exc).__name__}: {exc}"}
    return results


def main() -> None:
    budget = RequestBudget(MAX_HTTP_REQUESTS)
    cid, csec, env_presence = load_env_credentials()

    # 1. DNS Check
    hosts = [
        "identity.dataspace.copernicus.eu",
        "catalogue.dataspace.copernicus.eu",
        "sh.dataspace.copernicus.eu",
    ]
    dns_results = check_dns(hosts)
    connectivity_report = {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "dns": dns_results,
        "all_hosts_resolved": all(v["resolved"] for v in dns_results.values()),
    }
    (OUT_DIR / "connectivity_test.json").write_text(json.dumps(connectivity_report, indent=2), encoding="utf-8")

    if not connectivity_report["all_hosts_resolved"]:
        (OUT_DIR / "authentication_assessment.json").write_text(
            json.dumps({"authenticated": False, "reason": "DNS resolution failed", **env_presence}, indent=2),
            encoding="utf-8",
        )
        (OUT_DIR / "request_budget_audit.json").write_text(
            json.dumps({"total_requests": budget.count, "max_requests": MAX_HTTP_REQUESTS, "log": budget.log}, indent=2),
            encoding="utf-8",
        )
        print("STOPPED: DNS resolution failed")
        return

    # 2. OAuth2 Authentication
    transport = httpx.AsyncHTTPTransport(local_address="0.0.0.0")
    auth_report = {**env_presence, "token_url": TOKEN_URL, "authenticated": False}
    token = None
    try:
        with httpx.Client(timeout=httpx.Timeout(connect=15.0, read=60.0, write=15.0, pool=15.0),
                          transport=httpx.HTTPTransport(local_address="0.0.0.0")) as client:
            resp = client.post(
                TOKEN_URL,
                data={"grant_type": "client_credentials", "client_id": cid, "client_secret": csec},
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
            budget.record("auth", TOKEN_URL, resp.status_code)
            auth_report["http_status"] = resp.status_code
            if resp.status_code == 200:
                payload = resp.json()
                token = payload.get("access_token")
                auth_report["authenticated"] = bool(token)
                auth_report["expires_in"] = payload.get("expires_in")
                auth_report["token_type"] = payload.get("token_type")
            else:
                auth_report["error"] = f"HTTP {resp.status_code}"
    except Exception as exc:
        budget.record("auth", TOKEN_URL, None, f"{type(exc).__name__}: {exc}")
        auth_report["error"] = f"{type(exc).__name__}: {exc}"

    (OUT_DIR / "authentication_assessment.json").write_text(json.dumps(auth_report, indent=2), encoding="utf-8")
    if not token:
        (OUT_DIR / "request_budget_audit.json").write_text(
            json.dumps({"total_requests": budget.count, "max_requests": MAX_HTTP_REQUESTS, "log": budget.log}, indent=2),
            encoding="utf-8",
        )
        print("STOPPED: Authentication failed")
        return

    # 3. Catalogue Search (2020 and 2021 dry season: Jan 1 - Mar 31, cloudCover <= 15%)
    cx = (AOI_BBOX[0] + AOI_BBOX[2]) / 2.0
    cy = (AOI_BBOX[1] + AOI_BBOX[3]) / 2.0
    poly_wkt = (
        f"POLYGON(({AOI_BBOX[0]} {AOI_BBOX[1]}, {AOI_BBOX[2]} {AOI_BBOX[1]}, "
        f"{AOI_BBOX[2]} {AOI_BBOX[3]}, {AOI_BBOX[0]} {AOI_BBOX[3]}, {AOI_BBOX[0]} {AOI_BBOX[1]}))"
    )

    catalogue_results = {}
    selected = {}
    with httpx.Client(timeout=httpx.Timeout(connect=15.0, read=60.0, write=15.0, pool=15.0),
                      transport=httpx.HTTPTransport(local_address="0.0.0.0")) as client:
        for year in (2020, 2021):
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
            budget.record(f"catalogue_{year}", CATALOGUE_URL, r.status_code)
            if r.status_code != 200:
                catalogue_results[str(year)] = {"http_status": r.status_code, "error": r.text[:300]}
                continue
            items = []
            for p in r.json().get("value", []):
                cc = None
                for a in p.get("Attributes", []):
                    if a.get("Name") == "cloudCover":
                        cc = a.get("Value")
                items.append({
                    "id": p.get("Id"),
                    "name": p.get("Name"),
                    "acquisition_date": p.get("ContentDate", {}).get("Start"),
                    "cloud_cover": cc,
                })
            catalogue_results[str(year)] = {"count": len(items), "candidates": items}
            if items:
                # Pick lowest cloud cover candidate
                best = min(items, key=lambda x: (x["cloud_cover"] if x["cloud_cover"] is not None else 999.0))
                selected[str(year)] = best

    (OUT_DIR / "catalogue_search_results.json").write_text(json.dumps(catalogue_results, indent=2), encoding="utf-8")
    (OUT_DIR / "selected_observations.json").write_text(json.dumps(selected, indent=2), encoding="utf-8")

    if len(selected) < 2:
        (OUT_DIR / "request_budget_audit.json").write_text(
            json.dumps({"total_requests": budget.count, "max_requests": MAX_HTTP_REQUESTS, "log": budget.log}, indent=2),
            encoding="utf-8",
        )
        print("STOPPED: Could not find suitable observations for both 2020 and 2021")
        return

    # 4. Safe Streaming Download via Sentinel Hub Processing API (512x512, 5 bands)
    total_bytes = 0
    manifest = []
    validation_report = {}

    with httpx.Client(timeout=httpx.Timeout(connect=15.0, read=60.0, write=15.0, pool=15.0),
                      transport=httpx.HTTPTransport(local_address="0.0.0.0")) as client:
        for year, obs in selected.items():
            acq_dt = datetime.fromisoformat(obs["acquisition_date"].replace("Z", "+00:00"))
            day_start = acq_dt.strftime("%Y-%m-%dT00:00:00Z")
            day_end = acq_dt.strftime("%Y-%m-%dT23:59:59Z")
            req_body = {
                "input": {
                    "bounds": {"bbox": AOI_BBOX, "properties": {"crs": "http://www.opengis.net/def/crs/EPSG/0/4326"}},
                    "data": [{
                        "type": "sentinel-2-l2a",
                        "dataFilter": {"timeRange": {"from": day_start, "to": day_end}, "mosaickingOrder": "leastCC"},
                    }],
                },
                "output": {
                    "width": 512,
                    "height": 512,
                    "responses": [{"identifier": "default", "format": {"type": "image/tiff"}}],
                },
                "evalscript": EVALSCRIPT,
            }
            tmp_path = OUT_DIR / f"s2_l2a_{year}_{acq_dt.strftime('%Y%m%d')}.tif.tmp"
            final_path = OUT_DIR / f"s2_l2a_{year}_{acq_dt.strftime('%Y%m%d')}_rgbnir_scl.tif"

            with client.stream(
                "POST",
                PROCESSING_URL,
                json=req_body,
                headers={"Authorization": f"Bearer {token}", "Accept": "image/tiff"},
            ) as resp:
                budget.record(f"download_{year}", PROCESSING_URL, resp.status_code)
                if resp.status_code != 200:
                    err_body = resp.read().decode("utf-8", errors="replace")[:300]
                    manifest.append({"year": year, "status": "failed", "http_status": resp.status_code, "error": err_body})
                    continue

                obs_bytes = 0
                with open(tmp_path, "wb") as f:
                    for chunk in resp.iter_bytes(chunk_size=65536):
                        obs_bytes += len(chunk)
                        if total_bytes + obs_bytes > MAX_TOTAL_BYTES:
                            f.close()
                            tmp_path.unlink(missing_ok=True)
                            raise RuntimeError(f"Aborted: cumulative download would exceed {MAX_TOTAL_BYTES} bytes")
                        f.write(chunk)
                total_bytes += obs_bytes

            # Validate GeoTIFF before accepting
            sha256 = hashlib.sha256(tmp_path.read_bytes()).hexdigest()
            with rasterio.open(tmp_path) as src:
                arr = src.read()
                scl = arr[4]
                u_scl, c_scl = np.unique(scl, return_counts=True)
                scl_dist = {int(k): int(v) for k, v in zip(u_scl, c_scl)}
                val_info = {
                    "product_id": obs["id"],
                    "product_name": obs["name"],
                    "acquisition_date": obs["acquisition_date"],
                    "crs": str(src.crs),
                    "width": src.width,
                    "height": src.height,
                    "count": src.count,
                    "dtypes": list(src.dtypes),
                    "bounds": list(src.bounds),
                    "res": list(src.res),
                    "bytes": obs_bytes,
                    "sha256": sha256,
                    "scl_distribution": scl_dist,
                    "covers_loss_0008_and_0526": (
                        src.bounds.left <= 76.500917 and src.bounds.right >= 76.5165
                        and src.bounds.bottom <= 11.4805 and src.bounds.top >= 11.521333
                    ),
                    "valid": src.width == 512 and src.height == 512 and src.count == 5,
                }
            if val_info["valid"] and val_info["covers_loss_0008_and_0526"]:
                tmp_path.replace(final_path)
                manifest.append({"year": year, "status": "validated", "path": str(final_path), "bytes": obs_bytes, "sha256": sha256})
            else:
                tmp_path.unlink(missing_ok=True)
                manifest.append({"year": year, "status": "validation_failed", "bytes": obs_bytes})
            validation_report[year] = val_info

    (OUT_DIR / "download_manifest.json").write_text(json.dumps({
        "total_downloaded_bytes": total_bytes,
        "max_budget_bytes": MAX_TOTAL_BYTES,
        "files": manifest,
    }, indent=2), encoding="utf-8")
    (OUT_DIR / "data_validation_report.json").write_text(json.dumps(validation_report, indent=2), encoding="utf-8")
    (OUT_DIR / "request_budget_audit.json").write_text(json.dumps({
        "total_requests": budget.count,
        "max_requests": MAX_HTTP_REQUESTS,
        "log": budget.log,
    }, indent=2), encoding="utf-8")
    usage = shutil.disk_usage("D:\\")
    (OUT_DIR / "storage_audit.json").write_text(json.dumps({
        "drive": "D:\\",
        "free_gb_after_acquisition": round(usage.free / (1024**3), 2),
        "downloaded_mb": round(total_bytes / (1024**2), 4),
    }, indent=2), encoding="utf-8")

    print("PHASE_F_DONE")
    print("REQUESTS:", budget.count, "BYTES:", total_bytes)
    print("MANIFEST:", json.dumps(manifest, indent=2))
    print("VALIDATION:", json.dumps(validation_report, indent=2))


if __name__ == "__main__":
    main()
