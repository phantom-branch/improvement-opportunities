# Synthetic benchmarks (Issue #7)

All values invented solely for verification; no real client/site data or regional method applicability. Coordinates are synthetic grid coordinates (EPSG:32750 merely to exercise transforms). No upstream code/data copied. Generator and replay are in [tool README](../../../docs/tools/catchment-characterisation/README.md).

## Profile oracles

For linear 100→106 m over 3,000 m, the area is half 3,000×6 = 9,000 m²; slope 0.002 m/m = 2 m/km = 0.2%. Reversed series uses chainage from headwater, reversing x and z reconstructs the same profile.

For an outlet of 100 m, 90 m at chainage 100, 120 m at 300, the signed trapezoids are −500 and +1,000 m² → 500 m²; 2×500/90,000 = 0.011111... m/m. Using minimum datum instead adds 3,000 m² and gives 0.077777... m/m, not the outlet-based result. Negative case spans 100→90→95 m, areas −500 and −1,500 m² → −2,000, negative slope −0.044444... m/m, retained not clipped. Flat is zero. CSV stores analytic values; tests tolerate 1e-10 m² or 1e-12 m/m arithmetic rounding. Invalid profiles reject missing, nonfinite, nonmonotonic and duplicate chainage.

## Enumerated D8 fixture

10×10 10 m square grid, NW corner (500000, 7600100); fallback 5×5 20 m DEM same CRS. Main cells (row,col, zero based), upstream flow:
```text
(2,2) elevation 104
   \ SE (sqrt(200) m)
   (3,3) elevation 103       (3,5) elevation 103 from coarse
         \ SE                 / SW
          (4,4) UP elevation 102
             | S 10 m
          (5,4) elevation 101
             | S 10 m
          (6,4) DOWN elevation 100
             | S to sink (7,4), not in either basin
```

Other cells are zero-direction synthetic sinks. D8 and accumulation arrays set explicitly, not calculated from the DEM. Fine DEM missing at (3,5) is filled with coarse 103 m. Expected source index for this cell = 2; remaining 99 cells index 1. Two branch paths entering UP are unequal (2 diagonals vs 1 diagonal), so maximum connected path, not accumulation selection, determines length.

| ID | Full cells | Area m² | Planar centroid (E,N) | L m | Signed integral m² | EAS m/m |
|---|---:|---:|---|---:|---:|---:|
| DOWN | 6 | 600 | 500000+250/6, 7600100−260/6 | 20+2√200 | 20+6√200 | 2(20+6√200)/(20+2√200)² |
| UP | 4 | 400 | 500040, 7600065 | 2√200 | 2√200 | 1/√200 |

Counts include outlet cell, nested area overlap = 400 m², incremental downstream difference = 200 m², not regional full area. Expected DOWN outlet (500045,7600035), UP (500045,7600055). Analytic centroid is mean of equal squares' centres; path elevation list from outlet [100,101,102,103,104] or [102,103,104]. Diagonal step = √(10²+10²). Length tolerance 1e-7 m, geometry area 1e-6 m², centroid 1e-7 m; EAS 1e-10 m/m QGIS read-back. Transformed coordinates compared between independent QGIS and pyproj at 1e-8 degrees; not a claim of survey accuracy.

Other cases:
- edge: add two upstream diagonal cells to row zero; both basins blocked.
- nodata: remove fallback coarse cell; unresolved gap bordering contributing cells blocks both.
- negative: raise DOWN outlet to 110, making signed EAS negative; DOWN blocked, UP remains eligible for review.
- duplicate: add DUP at DOWN centre; both blocked, UP remains eligible.
- snap: shift DOWN east 2 m with 3 m approved tolerance; actual centre shift recorded 2 m, flag review.
- no_snap: same 2 m shift but tolerance zero, block.
- negative_acc: set DOWN accumulation −6; edge-underestimation indicator blocks instead of abs().

Portable exporter tests use intentionally inert file stubs and synthetic characteristic rows; they verify contract, numeric rules, input validation, provenance hashes and overwrite protection **not GIS**. Component replay and QGIS read-back exercise actual native geometry/raster I/O independently; live GRASS acceptance remains separate.
