# Rainfall input qualification fixtures

- `synthetic-arr.json`: invented values only, not physical design data.
  30 min × 1% AEP depth 24 mm -> 48 mm/h; 60 min × 1% 40 mm.
  Portable tests exercise handoff validation and a mocked reader boundary, not
  provider parser validation. No live HTTP whatsoever.
- `bathurst-worked-example.json`: small transcribed public BoM ARR87 worked
  example ([technical help, "Program Outputs", coefficient table example](https://www.bom.gov.au/water/designRainfalls/ifd-arr87/howtoIFDTool.shtml)).
  Published intensity 182 mm/h, duration 6 min, ARI 100 years -> independent
  18.2 mm. CC BY 4.0, © Commonwealth of Australia, Bureau of Meteorology.
  This is a transcription, not an original location response; retrieval time
  and datum unconfirmed, so reference-only. Tolerance 1e-12 mm for floating
  representation of arithmetic using the already rounded published number.
  The later [legacy replay](#legacy-and-mar-replay) separately evaluates the published coefficients within their valid duration range; never extrapolate them.
- `reference-manifest.json`: output of the optional native replay below, with
  source, actual recorded retrieval date and sampling caveat, input file
  SHA-256, selected events and normalized results. Only this small derived
  manifest is committed; no duplicate source JSON/raster. SHA-256
  `5372735e4031496cafd385e05b4c1070af88cb925eefceb8f44b21a6d9a33ea3`.

## Replay pinned authorised public reference (not routine CI)

Use a checkout/approved installation of [Ryan Tools](https://github.com/Chain-Frost/ryan-tools)
at `575409ad2a3f0be69ebdd052b54b8fd4aeec2480` (merged #351), NumPy, and the
original retained [reference files at test-data pin b7fca698](https://github.com/Chain-Frost/ryan-tools-test-data/tree/b7fca6986abb870564452c6ed8f886461e2e8a10/hydrology/spatial-ifd-nsw-2026-12-01).
Acquire these from the existing approved fixture repository, **not from
ARR/BoM**. The following four relative files under that reference root suffice:

- `arr-native-centres/r00_c00.json` (exact SHA `bf0e357cbdd4195a9cc65235f728c5f65a2c1990b7910d154e704055faaf1bc9`).
- `bom2016/catchment_depth_60min_01000aep.txt.asc`.
- `bom2016/catchment_depth_120min_01000aep.txt.asc`.
- `bom2016/catchment_depth_60min_10000aep.txt.asc`.

Original BoM file hashes and first-cell expected values are frozen in
`replay_native_reference.py`. Original capture metadata
`arr-native-centres/arr-native-captures.csv` records ARR response UTC
2026-12-01T06:19:30+00:00; the BoM raster's exact download time is not embedded,
so no date invented. Provider quantization and scalar datum not confirmed.
The ASCII source coordinates are GDA94, grid-edge lower-left 152.575, -29.625
with 6×6 cells of 0.025°; native north-west centre 152.5875, -29.4875.
The selected ARR sample used identical numbers provisionally, not proof of
actual provider datum. Reference values are extracted independently from row
one, column one of the original ASCII grids (no application raster reader).
For these selected events exact numerical agreement at source precision was
expected: prior Ryan #369 records exact agreement for all durations >=10 min.
No tolerance is fitted here and no blanket five-minute or WA parity claim.

From the repo root, install package and arrange Ryan Tools import using an
approved installed package or its checkout on PYTHONPATH. Then run:

```bash
python tests/fixtures/rainfall-inputs/replay_native_reference.py <fixture-root> <new-output.json>
```

The script reads the original files, verifies known hashes, coordinates and
header, compares three values and probes malformed/missing provider data
using synthetic temporary files. Output is deterministic; compare SHA to
the retained manifest. Use a new output path. Do not run with Python -O
(the reference script uses assertions). Reference-only, not project approval.

Original source: BoM 2016 Design Rainfall Data System and ARR Data Hub 2026v1.
BoM depths © Commonwealth of Australia 2016, Bureau of Meteorology; other ARR
data © Commonwealth of Australia (Geoscience Australia).
[Attribution](https://data.arr-software.org/about),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/),
[BoM disclaimer](https://www.bom.gov.au/disclaimer).
No endorsement. Check any extra datasets' permissions before reuse or distribution.

## Ancillary replay

`replay_ancillary_reference.py` is an additional optional, deterministic
read-only replay using the actual PyTUFLOW 1.3.1 package pinned by Ryan Tools,
not mocked readers or the provider API. Do not reach out to ARR/BoM to obtain
fresh inputs for this test. Obtain original authorised fixture copies from:

- [Ryan test-data pin b7fca698](https://github.com/Chain-Frost/ryan-tools-test-data/blob/b7fca6986abb870564452c6ed8f886461e2e8a10/hydrology/spatial-ifd-nsw-2026-12-01/results%282%29.json):
  `hydrology/spatial-ifd-nsw-2026-12-01/results(2).json`. Point -29.573,
  152.648; 2026v1; recorded capture 2026-11-28 12:18:59 UTC, received in
  the upstream reference collection 1 December 2026. The datum is not
  confirmed; layer versions are independently compared to displayed source
  metadata, not inferred from filename. SHA-256
  `ccbcf3a9a9966ce511d753d30ea175fa21e5f23aea17df67becf1213ed5cab68`.
- [Ryan Tools cached input fixtures at 575409ad](https://github.com/Chain-Frost/ryan-tools/tree/575409ad2a3f0be69ebdd052b54b8fd4aeec2480/tests/functions/hydrology/fixtures/arr_cached):
  `baseline.json`, `climate.json`, `point.csv`, `areal.csv`. Small
  upstream PyTUFLOW extracts; embedded release/retrieval dates unavailable.
  Baseline echoes the public point, but climate lacks coordinates. Do not
  treat any of them as current location-specific production data. In the
  reference receipt the received date for an undated extract denotes the
  date of local inspection, not original download. Known hashes are frozen
  in the replay and report. The point and areal CSVs are separate regional
  reference datasets, not verified downloads for this point.
- [Ryan pinned PyTUFLOW wheel](https://github.com/Chain-Frost/ryan-tools/tree/575409ad2a3f0be69ebdd052b54b8fd4aeec2480/repo-scripts/wheels/pytuflow/0121101650fd8e931af8d09cadb23bd43f6fefbd):
  `pytuflow-1.3.1-py3-none-any.whl`, upstream commit
  `0121101650fd8e931af8d09cadb23bd43f6fefbd`, SHA-256
  `b223a803d5c900b85c50855fc18128855dde016ac60e191de63043b440538fc3`.
  Install the approved wheel and its required import dependencies
  in a separate validation environment; no wheel or source code is copied
  into this repo (see upstream licensing). Replay does not require native
  TUFLOW model execution.

Independent comparisons: the [public Data Hub example](https://data.arr-software.org/?All=on&lat_coord=-29.573&lon_coord=152.648)
reviewed 3 December 2026 (displayed access time 03:03AM, timezone not supplied),
and [ARR Book 2 v4.2 Table 2.4.2](https://www.arr-software.org/pdfs/ARR_190514_Book2_V4.2.pdf#page=85)
printed p65. The official display supplies the loss, preburst, pattern ID and
climate-factor expected values; the guideline supplies the nine ARF
coefficients. 60-min 1% example preburst depth 88.3 × 0.455 = 40.1765 mm,
independently displayed as 40.2 mm; the input is explicitly the current 2030
point IFD, not the historical grid. Compare displayed rounded values exactly,
arithmetic within 1e-10 for numerical representation, 76 pattern increments
against independent Decimal normalization of the original weights. For
regional TP CSVs independently select the original ten rows per event
(60 min rare point; 720 min, 100 km² areal), compare every parsed increment and
duration/timestep closure; allow at most half the 0.01% published increment
quantum per increment in the summed 100% check. Test area is illustrative;
not a delineated catchment. Climate comparison is an unlocated reader
diagnostic, not evidence of site identity.

From the project root with the approved reader installed:

```bash
python tests/fixtures/rainfall-inputs/replay_ancillary_reference.py "<path-to-results(2).json>" "<path-to-ryan-arr_cached>" "<new-evidence.json>"
```

Use a new output path and normal Python (not `-O`); source hashes verified,
no original writes or network. [Derived reference evidence](ancillary-reference.json)
SHA-256 `c27886aea28d746e9acb6b91123d21758cbee7cf186c70e1cb06b3c39904e9f3`.
The source dates, region identities, assumptions and units in the script/report
distinguish these independent inputs rather than claiming one site snapshot.
ARR data © Commonwealth of Australia (Geoscience Australia), CC BY 4.0;
see [attribution](https://data.arr-software.org/about).

## Legacy and MAR replay

`legacy-climatology-reference.json` contains small numerical transcriptions
from official BoM help and public station statistics, reviewed 3 December
2026. SHA-256 `cc85249cca65dfaba3afe6c856ef470c341a4585ffac5a6f7bf646a795cfd0ca`.
No native source response, acquisition date or datum asserted; both are
reference-only. The source URLs and meanings are in the fixture. Published
annual station mean for station 012046 (available record 1898–2020) is
236.4 mm: twelve rounded monthly displays sum to 236.5 mm, so **retain
the Annual statistic**, not reconstructed rounded sum. 116 is the
equivalent record length, not 116 complete calendar years. Another capture
may show different statistics; do not silently refresh fixture values.
The Bathurst public coefficient table gives 181.908588514 mm/h at 6 min
100-year ARI (182 mm/h rounded). Compare the published nine-decimal
figure within half of its final digit, not a fitted tolerance.

```bash
python tests/fixtures/rainfall-inputs/replay_legacy_climatology.py
```

Run with the approved Ryan Tools pin `575409ad2a3f0be69ebdd052b54b8fd4aeec2480`,
Rasterio, Fiona, NumPy, Shapely and PyProj; actual GIS code, not mocked
calls. Script creates temporary synthetic GeoTIFF and GeoPackage only.
The north row of two 0.05° cells has MAR 100 and 400 mm/year, south row
NoData. Polygon covers the first north cell and exactly half the second;
same latitude band means independent physical weight ratio 2:1 and
analytic 200 mm/year. Check mean to 1e-6 mm/year (numerical error);
actual area closure within upstream 1e-6 relative tolerance.
Negative probes: intersected NoData, partial extent, mismatched CRS,
packed scale and inconsistent embedded units must reject. Raw and
geometry hashes built from each temporary file; no binary fixture or
nondeterministic GeoPackage hash committed. Run normally, not `-O`.
The test demonstrates raster intake/geometry weighting, not independent
comparison against a real WA AGCD/SILO grid or GRASS delineation.

## Perth point display replay

[perth-bom-point-reference.json](perth-bom-point-reference.json) is a
small **reference-only transcription** of public BoM2016 display facts
reviewed 3 December 2026, SHA-256
`b96339d54452a3e0e433245629c35e9d522f4103fe20b51cdecde03f3e4a4290`.
Each exact source URL, issue date, original DMS request, rounded decimal
request, nearest grid cell, units, selected display values and attribution
appear in the JSON. No original exports, original retrieval date, geographic
datum, confidential coordinate, or single simultaneous source snapshot are
asserted. Numerical data © Commonwealth of Australia 2016, Bureau of
Meteorology, CC BY 4.0 subject to
[BoM conditions](https://www.bom.gov.au/copyright) and notices. Changes to
display values must be reviewed against the provider, not regenerated from
the implementation. Full data retrieval is outside this replay.

```bash
python tests/fixtures/rainfall-inputs/replay_perth_bom_point.py
```

Use an approved PyRORB installation providing the actual BoM reader; tested
with source commit `a7fccacf1b964a598680803f47dcac208789b1bf`. Run normally
(not `-O`). Temporary generated CSVs exercise its documented synthetic
dialect, with explicit non-native marker and a subset of events (EY-only
subset uses an all-design title **for testing**, not an assertion about
native CSV layout). Each derived file has its own SHA-256; the original
native acquisition remains unverified. Expected deterministic derived hashes:

| Reference | Depth SHA-256 | Intensity SHA-256 |
| --- | --- | --- |
| North IFD | `52306798c8093903caf7945a7f9706a69377f3c97a85c051e8430f70e4b3160d` | `389c0b809768a192b5970db8d9d9795a6def8d9d32f6498a1a4cc7df4bd2c68f` |
| South IFD | `becbc4dcf6dbe00dcd0e3275445d4411f0bafe79cf4e788498c85b78b55e9e9a` | `23fa69964f241008e44bba5fdc3a5d7987c1104cd0b8d8f9db53d23830a2693b` |
| South EY | `58de85f322dad0c61b8df4ad53d384edb373759ce94802e7a990b0434ae90f5c` | `22ce4987a60fcc2f17a0e7da7c01e66fa9ff24cb5f4c0bcb134567597d83048d` |

Compare every parsed event and original label and units, all 33 pairs of
independently displayed depths/intensities. Convert normalized intensity
to depth against independent Decimal arithmetic within 1e-10 mm (float
representation). For rounded display comparisons, the allowed absolute
depth discrepancy is half the least printed depth digit plus duration in
hours times half the least printed intensity digit, not a fitted tolerance.
Largest observed residual = 0.384 mm; maximum rounding-budget fraction
0.705882. Check eight 1% events against published BoM2016 natural-log
duration-in-minutes coefficients, using the official
[help formula](https://www.bom.gov.au/water/designRainfalls/revised-ifd/?content=help).
For the log polynomial, bound coefficient rounding by
sum(half last coefficient digit × |ln(minutes)|^i), then exponentiate
the lower/upper log bounds; the displayed depth and duration-converted
intensity uncertainty intervals must each intersect that interval.
50-digit Decimal is used only for independent replay, not production
rainfall calculation. No reverse-fit of coefficients or interpolation.
Different north/south 24-hour 1% depths (139 and 138 mm) verify why the
cell identity matters, and south 24-hour 0.5 EY/0.2 EY (62.1/74.4 mm)
must not substitute for south 50%/20% AEP (56.0/72.9 mm). The EY display
has a separate issue date; this is reference evidence, not a joint
source capture.

The original BoM CSV intake was separately qualified in Ryan's
[Margaret River replay](https://github.com/Chain-Frost/ryan-tools/blob/main/docs/work/2026-11-28-nested-frequency-storms.md#29-november-2026--original-bom-export-acceptance-and-main-reconciliation);
no private original file was accessed, copied or republished here.

## Native catchment grid replay

`replay_bom_catchment_grids.py` consumes the same pinned original NSW
reference dataset as the earlier point replay; add the original common
projection member `bom2016/IFD2016_projection _epsg4283.prj` and original
`catchment-26775986/ahgf-26775986-gda94.json`. The latter is intact public
Geofabric V3.3 HydroID 26775986, service-returned GDA94, original geometry
SHA-256 `8c377b295735cdce5c5955b3f5df459d35d9f80a19da876d6fe5ceb726e65907`;
© Commonwealth of Australia (BoM) 2022, CC BY 4.0. See upstream
[reference source and geometry record](https://github.com/Chain-Frost/ryan-tools-test-data/tree/b7fca6986abb870564452c6ed8f886461e2e8a10/hydrology/spatial-ifd-nsw-2026-12-01).
Original BoM grid hashes are checked, acquisition date unknown, received
1 December 2026; no new source requests. Reference mode required.

```bash
python tests/fixtures/rainfall-inputs/replay_bom_catchment_grids.py <fixture-root> <new-manifest.json> <pinned-ryan-native-event-summary.csv>
```

The optional last argument enables the full 250-member batch (25 common
durations x ten supported explicit annual AEPs) compared to the independent
Australian Albers area results in Ryan #351's
[native-event-summary.csv](https://github.com/Chain-Frost/ryan-tools/blob/575409ad2a3f0be69ebdd052b54b8fd4aeec2480/docs/work/evidence/spatial-ifd/native-event-summary.csv)
(SHA-256 `c647d61d928f6ecb77324c9a58aae779288cc7ef9710e305a97f65414e5c94b9`).
The pinned member manifest establishes original raw hashes for all 250.
No new numerical tolerance: use upstream 1e-6 relative mean and area
criterion, accounting for independent geographic area method and raster
float representation. The three-event replay compares the same published
independent results; full and covered areas 7,167,168.173389 and
7,167,168.172926 m², five contributing cells. Full 250-member max absolute
error 1.38111317938e-7 mm. No repeat ARR/BoM provider equivalence claim.
The three-event derived [manifest](native-catchment-manifest.json) SHA-256
`7029fa3f90bb2f7d2c5e0fe3b48278ea9e8b5467f57b300c855392b309485dca`.
Two local replays byte-identical; floating representation on other GIS
versions may vary within the indicated numerical criterion.

Actual synthetic GIS replay uses only temporary original-format invented
2x2 grids, one full western plus half eastern cell in the same latitude
band, so independent area ratio 2:1 implies 40 and 80 mm at 60/120 min
(and 40 mm/h in both cases). NoData outside polygon excluded. Intersected
NoData, different registration, off-native grid anchor, wrong cell size
and incomplete polygon coverage rejected. Run with PROJ_NETWORK=OFF and
approved pinned Ryan/GIS installation, not Python -O. Portable CI exercises
the handoff contracts with a reader-boundary double; native replay separately
exercises the actual source readers. Do not redistribute original archives
or private geometry; this example contains only public derived evidence.
