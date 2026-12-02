# TUFLOW model review

Apply [the common review protocol](review-protocol.md). Begin with the actual run command/configuration, TUFLOW release/engine, nominated scenario and event. Review corresponding control files and logs; do not assume all files present in the folder are used.

## Checks

- Trace the active TCF and applicable TGC, TBC, ECF, materials, soils, event, rainfall and other control inputs according to the selected version and run configuration. Resolve includes, scenario/event substitutions, conditions, variables, relative paths and precedence. Identify expected but inactive or unreferenced files.
- For GIS inputs, verify actual dataset and layer names, readable records, relevant attributes and geometries, CRS/units, coverage and resolution. A GeoPackage existing on disk is not proof the intended layer was used.
- Confirm loaded file/layer evidence using the matched TLF/log, native check outputs or other supported diagnostics. Compare check outputs with intended inputs where available. Flag missing evidence, ignored commands, empty selections, stale logs or unresolved substitutions.
- Review terrain and breaklines, domain/cell size, roughness, hydraulic structures, initial conditions, rainfall and losses, boundary connections, hydrograph time/units, and expected scenario-specific differences.
- Apply the [rainfall input review](rainfall-review.md) where direct rainfall or generated hydrographs are relevant. Check consistency between hydrologic and hydraulic input events and avoid double application of losses or rainfall.
- Review run completeness, warnings, errors, mass balance, timestep/stability indicators and output coverage in context of the engine and settings. Avoid universal thresholds without a documented criterion.
- Verify selected result extraction, scenario pairing, critical duration, afflux/hazard and reporting inputs where in scope; distinguish input configuration issues from computed-output evidence.

Return a dependency matrix for each nominated run, with declaring line, active condition, resolved file/layer, existence, loaded evidence and applied evidence. Prioritise consequential omissions and discrepancies. Do not launch a model or mutate inputs without explicit authorisation.
