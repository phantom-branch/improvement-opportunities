# RORB model review

Apply [the common review protocol](review-protocol.md). Review the nominated RORB/RORBwin/PyRORB version, model configuration and run type. Reuse supported readers or native evidence where available rather than creating a parallel parser.

## Checks

- Identify effective run mode, active catchment, saved parameters, storm inputs and relevant included or generated files. Trace original CATG, STM, PAR and other required dependencies where applicable to that mode. Compare intended files against references, path resolution and actual run evidence.
- Check subcatchment IDs, areas, topology, reach connectivity, outlets, inflow assignments, routing parameters, distance definitions and units. Compare computed catchment area and relevant distances against GIS/reference data if provided.
- Check adopted kc, m, routing and loss parameters against documented basis; identify defaults or overrides and their actual precedence. Never infer effective saved settings from a report alone.
- Apply the [rainfall input review](rainfall-review.md) to the supplied design storms and model-effective inputs, including temporal pattern selection, time increment, pre-burst and loss treatment.
- Check requested AEPs, durations, patterns and scenarios against completed run evidence. Flag missing, duplicated or incorrectly mapped events.
- Check plausible discharge timing, peak and volume; verify applicable rainfall/excess/runoff/storage balance with appropriate boundary assumptions and output precision. Do not assume every model has the same balance definition.
- For ensembles, check statistic and critical-duration selection against the nominated method, including how the representative hydrograph is selected; do not substitute a synthetic median hydrograph unless explicitly required.
- Check output units, hydrograph time origin, interpolation/export and downstream boundary mapping where in scope.

Report effective parameter evidence, dependency audit, quantitative comparisons, findings and remaining native checks. Do not change the model or claim native agreement unless a matched run supports it.
