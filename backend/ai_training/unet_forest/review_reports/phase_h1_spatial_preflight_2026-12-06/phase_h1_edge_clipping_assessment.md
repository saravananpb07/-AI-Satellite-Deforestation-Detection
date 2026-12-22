# Phase H1 – Edge-Clipping Risk Assessment

- **Edge-Clipping Risk Classification:** **MODERATE** (touches northern boundary with `0` northern context pixels; `100%` of the 148-px candidate is inside the `512 × 512` grid)

## Evidence
- `LOSS-0008` northern bound (`11.521333333333333°N`, `row_min = 5744`) is **identical** to the northern bound of the Phase F/G `512 × 512` raster (`11.521333333333333°N`, `2.79 m` UTM bounding-box skew, **`0` pixel rows** of northern margin).
- Distances to other edges (`EPSG:32643`): `South = 4,619.91 m`, `East = 551.59 m`, `West = 3,917.86 m`.
- **Coverage:** `100.0%` (`148/148` pixels and the entire `104`-px contiguous loss core) are inside the Phase F/G raster (`0` pixels clipped outside `512 × 512`).
- **Limitation:** Because `LOSS-0008` touches `row 0`, `0` pixels of northern surrounding forest context exist in the `512 × 512` grid, and any actual disturbance extending north of `11.521333°N` is not visible without a northern buffer.
