# Improvement backlog

Proposed opportunities. Priorities are an initial suggestion, not assigned work. Do not start an item without explicit owner authorisation. Once assigned, check existing capabilities and create a scoped issue with acceptance criteria. Prefer tasks arising from real project delivery. This is a planning reference, not a live status register. Use the assigned GitHub issue and linked PR/work record to track progress. Do not edit this shared table for ordinary work-item progress; coordinate backlog changes separately.

| Priority | Opportunity | Initial deliverable and acceptance outcome |
| --- | --- | --- |
| High | Regional flood estimation | Catalogue supported Australian regional methods; implement separately verified equations and coefficients only after authoritative source and applicability are established. Produce auditable calculation records. |
| High | Regional RORB routing parameters | Identify regional kc, m and distance definitions, units and limits; compare independently worked examples and flag unsupported regions. |
| High | Regional rainfall losses and catchment scaling | Document applicable regional methods, adopted versus calculated values and independent reference cases. |
| High | RORB model review | Develop and trial a RORB review prompt against known issues and clean models; identify missing/inactive CATG, STM, PAR and rainfall settings. |
| High | TUFLOW model review | Develop and trial a TUFLOW review prompt; trace actual active control references, scenario substitutions, layers and execution evidence. |
| High | Model dependency audit | Develop reusable static dependency and execution-evidence checks; distinguish declared, resolved, existing, loaded and used inputs; test missing and inactive references. |
| High | Rainfall input QA | Develop and trial a rainfall review prompt; validate IFD, ARF, patterns, losses, pre-burst, climate adjustments and applied storm inputs. |
| High | Regional method review | Develop and trial a regional methods review prompt against verified examples and intentionally inapplicable cases. |
| High | Standard report tables | Editable Word tables for catchments, rainfall/losses, routing, survey, model scenarios, structures, critical durations and flood summaries; trace fields to source results. |
| High | QGIS project and style templates | Standard layer groups, styles, A4/A3 layouts and CRS selection/validation; verify in the intended QGIS version. |
| High | Model-to-report checks | Cross-check reported AEPs, units, parameters, peaks and adopted values against actual model outputs; preserve evidence references. |
| Medium | Independent hydraulic calculations | Rational Method, concentration time, Manning, culvert capacity and storage calculations; prioritise gaps not covered by existing packages. |
| Medium | Model completeness and revision comparison | Compare scenario/event matrix, missing runs, input changes and materially changed results. |
| Medium | Results processing | Critical-duration selection, hydrograph/volume comparisons, flood impacts, road overtopping and structure summary checks. |
| Medium | GIS QA | Terrain coverage, CRS, geometry, raster alignment, NoData, network connectivity and spatial difference checks. |
| Medium | Data and reference register | Record versions, sources, licences, transformations, coverage and reproducibility. |
| Medium | Plotting and reporting automation | Reusable editable source data, standard units and labels, reproducible hydrographs, frequency curves and long sections. |
| Medium | Project setup and archiving | Safe repeatable folder creation, dependency manifests, source/derived data separation and archive completeness. |
| Medium | Reference cases and regression fixtures | Retain independently verified, redistributable cases; add a case whenever a material defect is corrected. |

## Selecting the next item

Prioritise repeat frequency, error consequence, effort saved, feasibility, existing tool coverage and ability to verify results. An existing well-tested library or simple checklist may be a better solution than new code. Do not start all opportunities simultaneously.
