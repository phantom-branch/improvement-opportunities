# Design rainfall input review

Apply [the common review protocol](review-protocol.md). Identify the nominated design method/edition, location/catchment, AEP or EY terminology, duration and temporal patterns, and source dataset versions. Use the project's documented engineering criteria rather than impose a universal method.

## Checks

- Verify source IFD coordinates/area, depths versus intensities, units, duration and probability mapping, interpolation and any areal reduction. Reconcile source data with adopted input tables.
- Check applicable temporal pattern region, point/areal selection, event identifiers, time increment, storm duration, pattern fraction/percentage totals and scaled storm depth. Verify that pre-burst and storm rainfall are treated consistently with the adopted method.
- Trace ARF, climate change, initial and continuing losses, pre-burst adjustments and overrides. Record order of operations, units, applicability and effective parameters. Check that adjustments are neither omitted nor applied twice.
- Independently check representative storm depth totals and, where applicable, rainfall volume and excess depth using declared spatial and temporal weighting. Record tolerances justified by input/output precision.
- Compare all required event combinations with generated files and actual model references; check filename/event mappings, duplicate or missing combinations, time origins, units, interval conventions, no-data and nonfinite values.
- Distinguish source IFD, prepared rainfall, referenced rainfall, loaded rainfall and model-applied rainfall/excess. Verify the effective input through model logs, diagnostics or outputs where available.
- Review reporting tables against the actual adopted settings and identify unresolved data gaps.

Provide a reconciliation table for representative events and a coverage summary for the full nominated event set. Report actual source and model evidence. Do not invent missing regional values or presume an input is loaded because it exists.
