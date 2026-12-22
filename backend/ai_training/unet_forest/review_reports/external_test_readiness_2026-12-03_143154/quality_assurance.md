# Independent dataset quality assurance checklist

Run these checks only after the external dataset has been approved and acquired. None of these data-processing checks was executed in this read-only planning task.

| Check | Acceptance rule | Current status |
|---|---|---|
| Band identity and order | Parse source metadata; exactly B04, B03, B02, B08 once each, in that order. Reject missing/duplicate/unexpected bands. | NOT VERIFIED - no candidate imagery |
| Source and temporal provenance | All Sentinel observations are from the approved 2021 interval; source IDs and product versions retained. No 2020 image mixed with 2021 labels. | NOT VERIFIED |
| CRS and grid | All four bands, WorldCover, and QA share the final CRS, transform, width, height, and pixel alignment. Record both nominal and ground sampling. | NOT VERIFIED |
| Resolution and resampling | Reflectance uses an explicitly documented continuous-data resampler; categorical WorldCover/SCL uses nearest-neighbor. No unrecorded resampling. | NOT VERIFIED |
| Nodata and valid pixels | Nodata/zero handling follows source metadata; valid-pixel mask is separate from target mask. Invalid pixels are excluded from loss/evaluation and normalized to zero per the frozen training policy. | NOT VERIFIED |
| Cloud/shadow QA | QA is matched to the exact source observation; selected cloud/cirrus/shadow classes or probability threshold are recorded. No missing QA is interpreted as clear. Report clear/invalid fractions and per-patch coverage. | FAIL for local training source; NOT VERIFIED for future test data |
| QA coverage | Report QA availability per scene and per pixel; identify gaps. Test patches must meet the project-approved valid-pixel threshold. The existing pipeline uses a 90% valid fraction for patch selection; confirm that policy before reusing it for cloud-masked patches. | NOT VERIFIED |
| Labels | Raw WorldCover classes retained; binary target is exactly `class == 10`; nodata is not converted into background. Report forest/non-forest/invalid pixel counts. | NOT VERIFIED |
| Patch integrity | Every patch is 256 x 256; patch IDs include unique source geography/coordinates; no duplicate IDs, duplicate windows, or partial/out-of-bounds windows. | NOT VERIFIED |
| Geographic separation | Every test footprint is disjoint from all train/validation footprints and the configured exclusion buffer. Check polygons/coordinates, not just string IDs. | Candidate coordinates are distant; raster-level check NOT VERIFIED |
| Split isolation | Test patch manifest is absent from both train and validation manifests and is not used to fit normalization, choose thresholds, or tune checkpoints. | NOT VERIFIED |
| Normalization | Test loader reads training `normalization.json` unchanged. Assert values equal the frozen four-band values in the plan; prohibit test-derived mean/std. | NOT VERIFIED |
| Dataset/report preservation | Create a new, non-existing test version directory; assert current original/v2 datasets, source rasters, reports and checkpoints remain unchanged. | NOT VERIFIED - no data written |

## Acceptance evidence

Produce a machine-readable manifest with source-level and patch-level metadata, plus counts for valid pixels, cloudy/shadowed pixels, WorldCover classes, skipped patches, duplicates, and geography checks. Fail the preparation if the exact cloud QA join or train/validation separation cannot be demonstrated.
