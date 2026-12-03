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
  Do not implement the polynomial or extrapolate it.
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
