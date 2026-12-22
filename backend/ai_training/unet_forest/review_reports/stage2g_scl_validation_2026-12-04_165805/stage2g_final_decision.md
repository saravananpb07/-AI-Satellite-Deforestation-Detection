# Stage 2G — Final decision

## Access and integrity

- **PASS:** The single approved Bastar sample was read from exactly B02, B03, B04, B08, and SCL using bounded HTTP ranges.
- **PASS:** 609 total HTTP attempts (B02 122, B03 122, B04 122, B08 122, SCL 121), all accepted as HTTP 206 with matching `Content-Range` and `Content-Length`.
- **PASS:** 6,097,800 response-body bytes total; no response exceeded 1 MiB. No redirect was followed, no retry was attempted, and no full asset or raster file was saved.
- **PASS:** Four 10 m grids align; SCL is aligned at 20 m with a 2:1 pixel relationship and identical footprint. Both selected windows have the same EPSG:32644 extent.

## Radiometry

- **FAIL for direct compatibility with frozen preprocessing:** B02/B03/B04/B08 each report scale 0.0001 and offset -0.1, i.e. `reflectance = DN × 0.0001 - 0.1`.
- The frozen preprocessing scales stored DNs by 0.0001 without applying a per-band offset. The difference must not be silently ignored or corrected. The frozen normalization was not modified; do not use these samples as model input until the compatibility issue is explicitly resolved.

## Measured single-window quality

- Image-grid pixels: **65,536**.
- Valid pixels in each of B02/B03/B04/B08: **65,536 / 65,536**; common validity across all four bands: **65,536 / 65,536**.
- Native SCL valid pixels: **16,384 / 16,384**.
- Common valid across all five layers after nearest-neighbour mapping of SCL: **65,536 / 65,536**.
- Excluded/uncertain SCL classes: **508 / 65,536 (0.775146%)**. These comprise class 2 (dark/ambiguous) and class 7 (unclassified); classes 3, 8, 9, and 10 were absent in this window.
- SCL classes 4/5 with all image bands valid: **65,028 (99.224854%)**. Water class 6: **0**.
- These are sample measurements only. They are not scene-wide cloud, clear-pixel, forest-cover, or patch-yield estimates.

## Decision and stop

- **PASS, limited:** This one window is suitable for further controlled quality investigation only. It does **not** establish geographical independence from every existing split, that the wider Bastar area is suitable, or that an independent test dataset can be prepared.
- **UNKNOWN:** Forest/non-forest labels and balance, label validity, tile-wide patch yield, and non-overlap with every existing split. WorldCover and other regions were not accessed.
- **Not ready for model input:** The observed radiometry offset is incompatible with the frozen preprocessing as currently recorded.
- No WorldCover, patch creation, dataset/model/application changes, package installation, training, inference, or GPU work occurred. No raster output was persisted.
- Stop after this approved single-window validation. Further imagery access, label access, dataset preparation, or model work requires separate approval.
