# Stage 2G Phase B — Raster access and integrity

- Observation: `S2B_T44QNG_20210224T050117_L2A`; one approved central matched window.
- Access: **PASS**.
- UTC start/end: `2026-12-04T11:31:24.758359+00:00` / `2026-12-04T11:34:53.845367+00:00`.
- No redirects followed and no retry was attempted. Each outbound request was counted before sending.
- Every accepted range required HTTP 206, exact `Content-Range`, matching `Content-Length`, and no more than 1 MiB.
- Raster bytes remained in memory; no complete asset, raster temp file, or raster output was saved.

| Asset | Exact URL | Advertised object bytes | Attempts | 206 | Other status | Redirects | Received bytes | Decoded |
|---|---|---:|---:|---:|---:|---:|---:|---|
| B02 | `https://e84-earth-search-sentinel-data.s3.us-west-2.amazonaws.com/sentinel-2-c1-l2a/44/Q/NG/2021/2/S2B_T44QNG_20210224T050117_L2A/B02.tif` | 209824302 | 122 | 122 | 0 | 0 | 1425977 | PASS |
| B03 | `https://e84-earth-search-sentinel-data.s3.us-west-2.amazonaws.com/sentinel-2-c1-l2a/44/Q/NG/2021/2/S2B_T44QNG_20210224T050117_L2A/B03.tif` | 218296083 | 122 | 122 | 0 | 0 | 1479541 | PASS |
| B04 | `https://e84-earth-search-sentinel-data.s3.us-west-2.amazonaws.com/sentinel-2-c1-l2a/44/Q/NG/2021/2/S2B_T44QNG_20210224T050117_L2A/B04.tif` | 227920396 | 122 | 122 | 0 | 0 | 1537756 | PASS |
| B08 | `https://e84-earth-search-sentinel-data.s3.us-west-2.amazonaws.com/sentinel-2-c1-l2a/44/Q/NG/2021/2/S2B_T44QNG_20210224T050117_L2A/B08.tif` | 241505300 | 122 | 122 | 0 | 0 | 1616579 | PASS |
| SCL | `https://e84-earth-search-sentinel-data.s3.us-west-2.amazonaws.com/sentinel-2-c1-l2a/44/Q/NG/2021/2/S2B_T44QNG_20210224T050117_L2A/SCL.tif` | 3328046 | 121 | 121 | 0 | 0 | 37947 | PASS |

**Aggregate:** 609/1000 attempts; 6097800/135266304 received bytes; max range request 1048576 bytes.
**Stop reason:** None; all five bounded reads completed.

## Raster metadata

| Asset | CRS | Dimensions | Resolution | Transform (GDAL) | Extent | Type / nodata | Scale / offset |
|---|---|---|---|---|---|---|---|
| B02 | EPSG:32644 | 10980 × 10980 | 10.0 × 10.0 m | `[499980.0, 10.0, 0.0, 2200020.0, 0.0, -10.0]` | `[499980.0, 2090220.0, 609780.0, 2200020.0]` | uint16 / 0.0 | [0.0001] / [-0.1] |
| B03 | EPSG:32644 | 10980 × 10980 | 10.0 × 10.0 m | `[499980.0, 10.0, 0.0, 2200020.0, 0.0, -10.0]` | `[499980.0, 2090220.0, 609780.0, 2200020.0]` | uint16 / 0.0 | [0.0001] / [-0.1] |
| B04 | EPSG:32644 | 10980 × 10980 | 10.0 × 10.0 m | `[499980.0, 10.0, 0.0, 2200020.0, 0.0, -10.0]` | `[499980.0, 2090220.0, 609780.0, 2200020.0]` | uint16 / 0.0 | [0.0001] / [-0.1] |
| B08 | EPSG:32644 | 10980 × 10980 | 10.0 × 10.0 m | `[499980.0, 10.0, 0.0, 2200020.0, 0.0, -10.0]` | `[499980.0, 2090220.0, 609780.0, 2200020.0]` | uint16 / 0.0 | [0.0001] / [-0.1] |
| SCL | EPSG:32644 | 5490 × 5490 | 20.0 × 20.0 m | `[499980.0, 20.0, 0.0, 2200020.0, 0.0, -20.0]` | `[499980.0, 2090220.0, 609780.0, 2200020.0]` | uint8 / 0.0 | [1.0] / [0.0] |

## Radiometry comparison

Frozen preprocessing uses stored DN × 0.0001 without applying a per-band offset. Source metadata with a nonzero offset is not silently reconciled.

| Band | Scale | Offset | Effective formula | Scale check | Offset check | Overall |
|---|---:|---:|---|---|---|---|
| B02 | 0.0001 | -0.1 | DN × 0.0001 + -0.1 | PASS | FAIL/UNKNOWN | **FAIL** |
| B03 | 0.0001 | -0.1 | DN × 0.0001 + -0.1 | PASS | FAIL/UNKNOWN | **FAIL** |
| B04 | 0.0001 | -0.1 | DN × 0.0001 + -0.1 | PASS | FAIL/UNKNOWN | **FAIL** |
| B08 | 0.0001 | -0.1 | DN × 0.0001 + -0.1 | PASS | FAIL/UNKNOWN | **FAIL** |
