# Patch Yield Assessment

**Status: NOT ESTIMATED — exact-product assets were not acquired.**

No raster pixels were available to calculate AOI coverage, common validity, cloud/shadow exclusions, or the percentage of valid pixels in 256 × 256 windows. Therefore, a numeric usable-patch estimate would be unsupported.

The existing project convention is 256 × 256 patches with 256-pixel stride and a 90% valid-pixel threshold, as recorded in the prepared validation workflow. A later estimate must count only windows in the actual intersection of each representative MGRS tile footprint and its candidate AOI. One product tile is not full-AOI coverage. Do not create patch files or add any data to the existing train/validation shards.

Both regional yields are **unknown**, not zero. The blocker is content-endpoint authorization, not a measured image-quality failure.
