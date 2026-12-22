# Stage 2G — Bastar single-window patch-yield assessment

## Result

- **PASS, sample-only image/SCL QA screen.** One preselected 256 × 256 image window and its matching 128 × 128 SCL window were inspected in memory.
- Candidate windows measured: **1**. Patches created: **0**.
- Common valid pixels across B02/B03/B04/B08 and SCL: **65,536 / 65,536 (100.000000%)**.
- The reference 90% image/SCL-only validity screen is **PASS** for this one window.
- SCL excluded/uncertain classes (0, 1, 2, 3, 7, 8, 9, 10, 11): **508 / 65,536 (0.775146%)** on the 10 m-equivalent grid.
- SCL clear-land classes 4/5 with all four image bands valid: **65,028 / 65,536 (99.224854%)**.
- Water class 6 with all four image bands valid: **0**.

Native 20 m SCL counts: class 2 dark/ambiguous = 58 (0.354004%); class 4 vegetation = 1,844 (11.254883%); class 5 not vegetated = 14,413 (87.969971%); class 7 unclassified = 69 (0.421143%). Other SCL classes were absent in this sample.

## Interpretation and limitations

The validity threshold result applies only to image and SCL coverage; it does not establish label validity or that this is an eligible training/evaluation patch. SCL classes 4 and 5 are not forest ground truth, and a favorable SCL screen does not prove a cloud-free observation.

WorldCover and labels were not accessed. Forest/non-forest balance, label alignment, geographical split independence, and full test-dataset patch yield remain **UNKNOWN**. No scene-wide or AOI-wide yield is inferred from this one window.

The four image bands carry metadata offset -0.1, while frozen preprocessing applies scale 0.0001 without an offset. This is a **radiometry compatibility FAIL** for direct use under that frozen preprocessing; do not use these data as model input or change normalization without separate approval.
