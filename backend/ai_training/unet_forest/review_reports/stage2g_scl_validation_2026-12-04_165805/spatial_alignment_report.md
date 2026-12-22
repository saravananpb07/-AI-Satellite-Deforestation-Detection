# Stage 2G — Spatial alignment report

One approved matched window only; no other spatial window was read.

| Asset | CRS | Dimensions | Resolution | Transform (GDAL) | Full extent | Window col,row,width,height | Window extent |
|---|---|---|---|---|---|---|---|
| B02 | EPSG:32644 | 10980 × 10980 | 10.0 × 10.0 m | `[499980.0, 10.0, 0.0, 2200020.0, 0.0, -10.0]` | `[499980.0, 2090220.0, 609780.0, 2200020.0]` | `[5376, 5376, 256, 256]` | `[553740.0, 2143700.0, 556300.0, 2146260.0]` |
| B03 | EPSG:32644 | 10980 × 10980 | 10.0 × 10.0 m | `[499980.0, 10.0, 0.0, 2200020.0, 0.0, -10.0]` | `[499980.0, 2090220.0, 609780.0, 2200020.0]` | `[5376, 5376, 256, 256]` | `[553740.0, 2143700.0, 556300.0, 2146260.0]` |
| B04 | EPSG:32644 | 10980 × 10980 | 10.0 × 10.0 m | `[499980.0, 10.0, 0.0, 2200020.0, 0.0, -10.0]` | `[499980.0, 2090220.0, 609780.0, 2200020.0]` | `[5376, 5376, 256, 256]` | `[553740.0, 2143700.0, 556300.0, 2146260.0]` |
| B08 | EPSG:32644 | 10980 × 10980 | 10.0 × 10.0 m | `[499980.0, 10.0, 0.0, 2200020.0, 0.0, -10.0]` | `[499980.0, 2090220.0, 609780.0, 2200020.0]` | `[5376, 5376, 256, 256]` | `[553740.0, 2143700.0, 556300.0, 2146260.0]` |
| SCL | EPSG:32644 | 5490 × 5490 | 20.0 × 20.0 m | `[499980.0, 20.0, 0.0, 2200020.0, 0.0, -20.0]` | `[499980.0, 2090220.0, 609780.0, 2200020.0]` | `[2688, 2688, 128, 128]` | `[553740.0, 2143700.0, 556300.0, 2146260.0]` |

- Four 10 m bands mutually aligned: **PASS**.
- SCL grid aligned at 20 m, exact 2:1 relation and same footprint: **PASS**.
- Matched sample window footprints: **PASS**.
- SCL is categorical; mapping used nearest-neighbour (2× replication only on a verified aligned grid).
- Window-level findings do not establish cloud-free coverage or scene-wide data validity.
