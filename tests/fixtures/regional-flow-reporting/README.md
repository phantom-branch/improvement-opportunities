# Synthetic source snapshots and XLSX example

Public synthetic inputs only, no client catchments or live RFFE calls. `NODE`, `SMALL` and `NOT_PILBARA` are selected from the synthetic PR #5 fixture at `cf0d2c33d722a2b35d146565d16908239f6b4159`; `NO_RESULT` is deliberately missing area, slope and geometry evidence. All coordinates are synthetic testing assumptions, not surveyed project data.

Two artificial RFFE rows for NODE (50% and 1% annual AEP) use independently specified arbitrary numbers 123.456789012345 and 987.654321098765 m³/s and bounds half/twice those values, respectively. They are not returned by RFFE. Request identifiers were generated locally with the actual PR #5 CLI. The input/review CSVs are provided to reproduce the source run using that exact version.

Source run and diagnostic comparison were generated offline with actual PR #5 and PR #19 code, not by the reporting module. `run/` and `comparison/` are immutable hash-bound snapshots. Preserve line endings; adjacent task-specific .gitattributes prevents conversion on Windows. Do not edit or refresh expected values to make tests pass. The output manifest records original producer times; replay may have different timestamps and hashes.

Independent report controls: 4 catchments × 3 methods × 6 events = 72 source rows. 12 calculated Flavell, 2 artificial external results, 16 not imported, 12 outside sample, 12 unsuitable region, 12 missing inputs, 6 RFFE inputs unavailable. Thus 14 numeric and 58 blank peak flows. 24 comparison rows; 6 diagnostic maxima and 18 unavailable. NODE's first Flavell source record: 190.59110744764916 m³/s, source ARI 2 years, nominal 50%, calculated annual AEP 39.346934028736655%. These are frozen **reporting parity** benchmarks, not an independent qualification of hydrology equations; PR #5 has its separate calculation benchmarks. Numeric comparisons use relative tolerance 1e-14, zero absolute tolerance; categories and missing cells exact.

To regenerate from the pinned source tools in separate approved environments:

1. Run PR #5 CLI (`python -m improvement_opportunities.regional_flow --inputs synthetic_inputs.csv --output <new-initial-directory>`) and confirm synthetic reviewed RFFE IDs match the generated request manifest.
2. Run PR #5 again with `--rffe-results synthetic_rffe_review.csv --output <new-run-directory>`.
3. Run PR #19 CLI (`python -m improvement_opportunities.regional_flow_comparison --run <new-run-directory> --output <new-comparison-directory>`).
4. Run Issue #10 CLI (`python -m improvement_opportunities.regional_flow_reporting --source <new-run-directory> --comparison <new-comparison-directory> --output <new-report-directory>`).

Never overwrite the fixtures. `example/` is the workbook and completed report manifest from the frozen source snapshots, written by openpyxl 3.1.5. The 0.1.1-review report layout presents nine-column flow summaries, a compact catchment table and expandable audit fields. Source run/comparison snapshots are unchanged. Native Excel review remains outstanding.
