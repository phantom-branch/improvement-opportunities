# Western Australian ARR1987 regional peak-flow methods — source and eligibility catalogue

**[Issue #22](https://github.com/phantom-branch/improvement-opportunities/issues/22), IMP-053. Review checkpoint, 4 December 2026 AWST. No approved numerical methods.** This catalogue extends [Goldfields PR #11](https://github.com/phantom-branch/improvement-opportunities/pull/11) to all WA regions, records the original source arithmetic and gates, and is not a design recommendation. See [workflow](../tools/arr1987.md) and [work record](../work/issue-22-arr1987.md). Existing Flavell/RFFE implementations remain separate.

## Source, edition and data rights

| ID | Primary reference and locator | Actual evidence / outstanding |
| --- | --- | --- |
| A87 | Institution of Engineers, Australia (1987), *Australian Rainfall and Runoff: A Guide to Flood Estimation*, Vol. 1, Book IV §§1.3.2, 1.4.7, pp. 2–3, 15–20, 22, Fig. 1.7, eqs. (1.1), (1.13)–(1.34); worked examples p.20. Vol. 2 Fig. 5.8 (MAR), Book II §1 (IFD), Book V §2.6.2 (EAS), §3.6.2 (RORB). [BoM bibliography](https://www.bom.gov.au/water/designRainfalls/arr87.shtml). | Actual previously supplied 7-page two-page-spread scan, 6,818,438 bytes, SHA-256 `dbf71741cbd18f4885dd3c5aedec3f8f2bef11448d28cdc27d36c7a80c0b2c63`; visual inspection of pp.2–3, 15–20, 22–23 and Fig.1.7, against PR #11. Title/printing leaf, complete rainfall charts and cited chapters absent. No source images or workbook redistribution. Owner must confirm printing, final equation/factor extraction rights and source permissions before enabling production tables. |
| MR-PRM | Main Roads WA, [Probabilistic Rational Method](https://www.mainroads.wa.gov.au/technical-commercial/technical-library/road-traffic-engineering/drainage-waterways/design-flows/probabilistic-rational-method/), version 2A, 29 Mar 2019, §§4.1–4.2 eq. (4.1). | Official corroboration; warns about Goldfields physical subtypes and large uncertainty. The referenced table 4.2 is not displayed on the page. |
| MR-IFM | Main Roads WA, [Streamflow Based Methods](https://www.mainroads.wa.gov.au/technical-commercial/technical-library/road-traffic-engineering/drainage-waterways/bridge-waterways/streamflow-based-methods/), v2A 29 Mar 2019, §1.2 Tables 2.1/2.2, [Index Method](https://www.mainroads.wa.gov.au/technical-commercial/technical-library/road-traffic-engineering/drainage-waterways/design-flows/index-method/) §§5.1–5.2. | Independently corroborates seven IFM formulae and their factors; recommends checking evidence especially for small steep catchments in Gascoyne/Pilbara/Goldfields. Website cites 2001 for Vol.1 and 1987 for Vol.2; do not infer identical editions. |
| F12 | D. Flavell (2012), *Design flood estimation in Western Australia*, AJWR 16(1) 1–20, [DOI](https://doi.org/10.7158/13241583.2012.11465400), §§3–8. | Original author study argues data quality/length and peak extrapolation constrain ARR87 NW/Kimberley reliability, supplies later regional methods. Reuse PR #5 and PR #11's reviewed source evidence; #17 is separately held. No FLAVELL code here. |
| DY14 | Davies & Yip (2014), [Pilbara Regional Flood Frequency Analysis](https://www.jdahydro.com.au/images/publications/2014_Pilbara_Region_Flood_Frequency_Analysis.pdf), pp.182–189, especially §§2, 7. | Original updated index-flood investigation using longer records; separate from ARR87. Do not import newer factor tables under an ARR87 method ID. |
| BOM87 | BoM [ARR87 IFD overview](https://www.bom.gov.au/water/designRainfalls/ifd-arr87/), [technical help](https://www.bom.gov.au/water/designRainfalls/ifd-arr87/howtoIFDTool.shtml), [transition guidance](https://www.bom.gov.au/water/designRainfalls/ifd/transition-guidance.shtml). | Archived IFD generation, original charts and curve coefficients, 5 min–72 h; live provider availability and datum not verified here. Guidance rejects mixing modern IFD with old probabilistic rational calibration. |
| A4 | [Current national ARR site](https://arr.ga.gov.au/), ARR Book 3 Ch.3, regional flood frequency estimation. | Modern method distinct from ARR87; RFFE service via #6, not another local equation engine. |
| WKB | [Regional Method Flow v2.xlsx, pinned 6cb86e7c](https://github.com/Chain-Frost/excel-resources/blob/6cb86e7c4bece209099891ab7004d074bd02598b/workbooks/Regional%20Method%20Flow%20v2.xlsx). | Actual LFS object recovered; sha256 `8867d72b4a28512d77642cc660e11157b3e05394fcd4f2a343f9800645d1f1a1`; openpyxl 3.1.5 formula inspection; prior PR #11 cached workbook review. Source licences require owner review before copying implementation/assets, none copied. |

Obtain Flavell, Martin & Belstead (1987), *Flood estimation procedures for Western Australia*, Main Roads Technical Report 50T (A87 p.23 bibliography), title/edition leaves and full ARR87 Volumes 1/2 from a library/authorised archive. No 50T copy retrieved. Recheck applicability, interpolation and original calibration site information before adopting equations. Public project reports in PR #11 illustrate historical practices but do not establish methodology or independent holdout validity.

## Regions and physical classes

A87 Fig.1.7 (printed p.15) is a schematic climate/rainfall map with North West subregions and overlap, not a machine-resolvable GIS boundary. Broad identifiers:

| Region ID | Subregions / physical classifications | Source map and limitations |
| --- | --- | --- |
| south_west | Jarrah laterite, jarrah loam, low jarrah sand, karri loam (split by clearing) | Zone 1, high winter rainfall; field soil type and land cover required, not just rainfall. |
| wheatbelt | Wandoo woodland/agricultural cleared loam, loam/laterite, sand, Albany sandy | Zones 2/3, medium/low winter rainfall. Albany sandy is an explicitly recommended analogue, not South West forest. |
| pilbara | Loamy soils | North West schematic Pilbara subregion; differentiate from Gascoyne and arid interior. |
| gascoyne | Gascoyne | North West subregion, noticeably different flood magnitudes; insufficient firm equation recommendations. |
| kimberley | Mixed shallow sand/loam/bare rock, Mitchell Plateau | Zones 6/7 summer rainfall; p.15 broad climate classification mentions 380–850 mm, while p.19 regression sample and equations explicitly apply to 450–850 mm. Do not silently extend to 380 mm. Mitchell Plateau sample 1050–1420 mm; only PRM analogy is stated. |
| arid_interior | Eastern Goldfields | Zones 4/5 arid; p.20 has only one catchment. Administrative Goldfields boundaries, centroid alone and MAR alone are not sufficient. |

For each full catchment, reviewer overlays surveyed outlet, connected polygon and original Fig.1.7 / an authorised georeferenced source, checks coverage, records version/georeferencing error, and checks field evidence: actual soils, vegetation, percent cleared, urban/mining disturbance, rock, channel/storage/connectivity, event/rainfall climate and representativeness. Crossing or near uncertain map boundaries: list each potentially relevant region; do not blend coefficients, split the catchment mechanically, or adopt most numerous pixel/centroid region. Unknown, inappropriate physical class or out-of-domain catchments are held for engineer assessment or site-specific routing/FFA. No verified regional polygons have been obtained; software requires explicit confirmation and sources, not coordinates-to-region inference.

## Equations and frequency-factor register (reference only)

Notation A = full connected area km²; L = mainstream length km (outlet to the remotest boundary); Se = equal-area stream slope m/km; LSe in m; P = catchment-average annual rainfall mm/year from legacy source; CL = **percentage** of catchment cleared (0–100, not 0–1 fraction or natural rock cover). Statistical PRM uses reference C10, except Pilbara C2, and representative duration tc hours. At source ARI Y, QY = 0.278 A CY I(tc,Y), CY = Cref × CY/Cref. Intensity is original point mm/h (not depth, no ARF per A87 p.16). Eq. (1.1) and examples include A; scan of eq. (1.13) has a handwritten A correction, so use eq. (1.1) as authoritative unit definition. Do not substitute Bransby Williams tc, cap C at 1, or reapply losses. MR-PRM confirms statistical C can exceed one. IFM QY = Qref × QY/Qref; no design IFD, only the catchment/MAR/clearing inputs shown. C-ratios and Q-ratios are distinct.

All source factor headings have ARIs 2, 5, 10, 20, 50 years. No 100-year, shorter frequent events, growth-factor extrapolation or AEP conversion approved. The following formula facts assist source review; variable-node table locators identify original values to be confirmed for implementation, not a redistributable calibration dataset.

| Branch / equation refs | PRM duration, reference coefficient | IFM reference discharge | Frequency factor location, reference event / axis |
| --- | --- | --- | --- |
| SW jarrah laterite, pp.16–17 (1.14–1.16) | tc=2.31 A^0.54; C10=0.0312 × 10^(0.0043 CL) × (LSe)^0.24 | Q2=8.22e-9 A^0.73 P^2.22 (LSe)^0.28 10^(0.0064 CL) | C10 p.16, Q2 p.17 (MR-IFM Table 2.2); clearing nodes 0,50,100%; worked example uses linear interpolation. |
| SW jarrah loam, p.17 (1.17–1.19) | tc=2.31 A^0.54; C10=0.215 × 10^(0.0073 CL) | Q2=3.68e-8 A^0.68 P^2.29 10^(0.0081 CL) | p.17 constant C-ratios 0.57/0.80/1/1.20/1.42 and Q-ratios 1/1.75/2.55/3.50/5.10. |
| SW low jarrah sand p.17 iii | Same as jarrah laterite, separate applicability sample | Same as jarrah laterite | Same clearing nodes. |
| SW karri loam (≤15% clearing), p.17 iv (1.20–1.22) | tc=2.31 A^0.54; C10=0.0656 A^0.22 | Q2=6.01e-9 A^0.87 P^2.41 | p.17 C-ratios 0.79/0.91/1/1.08/1.16; Q-ratios 1/1.51/1.94/2.40/3.05. >15% use jarrah loam branch as separate explicit class; printed sample clears to 16.5% but method rule is ≤15%. |
| Wheatbelt 75–100% cleared loam, p.18 (1.23–1.25) | tc=0.76 A^0.38; C10=0.346 L^-0.42 | Q5=2.77e-6 A^0.52 P^2.12 | p.18 C-ratios 0.41/0.65/1/1.54/2.20, Q-ratios 0.48/1/1.84/3.23/6.10. |
| Wheatbelt loam/laterite, p.18 (1.26–1.28) | tc=0.76 A^0.38; C10=0.106 L^-0.32 10^(0.0042 CL) | Q5=0.304 A^0.60 10^(0.0052 CL) | p.18 C-ratios 0.43/0.67/1/1.45/1.98; Q-ratios 0.50/1/1.76/3.05/5.65. |
| Wheatbelt sand p.18 iii; Albany sand p.18 iv | Same loam/laterite PRM (sand tendency to overestimate) | Same loam/laterite IFM | Same factor rows, distinct physical classification/Albany sample. |
| Pilbara loam, pp.18–19 (1.29–1.31) | tc=0.56 A^0.38; C2=0.307 L^-0.20 | Q5=0.000673 A^0.72 P^1.51 | p.19 C-ratios 1/1.46/2.21/3.60/5.20; IFM p.19 and MR-IFM Table 2.2 area nodes 1,10,100,1000,10000 km², piecewise log-log, Q5 = 1 at every node. |
| Kimberley 450–850 mm, p.19 (1.32–1.34) | tc=0.56 A^0.38; C10=0.77 L^-0.23 | Q2=9.34 A^0.56 | p.19 PRM mainstream nodes 1,10,100,250 km, IFM area nodes 1,10,100,1000,10000 km²; piecewise log-log, no extrapolation. |
| Mitchell Plateau p.19 ii | Explicit Kimberley PRM analogue; own domain | No IFM recommendation | Same PRM mainstream nodes; source sample within nodes. |
| Eastern Goldfields pp.19–20 | Wheatbelt loamy (1.23/1.24), NOT (1.29/1.30) | No verified distinct IFM | p.20 Arid C-ratios 0.34/0.70/1/1.28/1.62. One 13-year record; not a firm generic estimator. Separate woodland comparison per MR-PRM uses Wheatbelt mixed-soil factors, not an automatic override. |
| Gascoyne p.19 ii | No firm recommendation | No firm recommendation | None; no borrow from Pilbara. |

No full production growth-factor grid is published in code: independently verify all table nodes with authorised primary source, exact printing and rights before implementation. Source log-log interpolation between nodes x1,x2 uses log(f) = log(f1) + [log(x/x1)/log(x2/x1)] log(f2/f1) for positive x,f; source clearing interpolation reproduced by example; no global fitted curves. Table factors represent marginal/regional statistics, not an adopted confidence interval. The original p.16 permits interpolation; no approved extrapolation in this workflow even though original p.15 discusses less reliable extrapolation. All method IDs in `catalogue.py` are held.

## Conservative sample screening register

Printed observed sample marginals, not published hard cutoffs or validated joint domains. All require full A/L/Se/P for suitability, even if not equation predictors; SW/Wheatbelt branches also require CL. Alias samples follow explicit source subregion recommendations (do not apply two unrelated geographical samples as a universal union). Derived LSe is only for relevant branches. Runtime reports out-of-range without clipping. See p.16 notes on standard error and p.15–16 on poorer reliability, especially at high ARI.

| Source, method branch | Count | A km² | L km | Se m/km | P mm/year | CL % / LSe m |
| --- | ---: | --- | --- | --- | --- | --- |
| pp.16–17 jarrah laterite PRM | 27 | .725–544 | .7–47 | 2.3–48.9 | 730–1300 | 0–65 / 34.2–296 |
| pp.16–17 jarrah laterite IFM | 28 | .725–688 | .7–53 | 2.3–48.9 | 730–1300 | 0–65 / 34.2–296 |
| p.17 jarrah loam PRM | 14 | .818–458 | .57–59.4 | .96–74.3 | 650–1200 | 0–100 |
| p.17 jarrah loam IFM | 18 | .818–4030 | 1.57–237 | .96–74.3 | 650–1275 | 0–100 |
| p.17 low jarrah sand both | 4 | 18.9–1850 | 6.4–107 | 1.65–10.5 | 815–1100 | 30–65 / 56.7–258 |
| p.17 karri loam both | 6 | 2.08–906 | 3.17–47.6 | 2.44–20 | 1070–1410 | ≤15 method rule |
| p.17 karri >15% | alias | per jarrah loam branch | same | same | same | >15–100 |
| p.18 Wheatbelt highly cleared both | 12 | .034–20500 | .492–440 | .65–40.3 | 300–600 | 75–100 |
| p.18 Wheatbelt loam/laterite both | 20 | .034–20500 | .492–440 | .65–83.4 | 300–680 | 0–100 |
| p.18 Wheatbelt sandy | alias | same loam/laterite ranges pending specific domain | same | same | same | 0–100 |
| p.18 Albany sand both | 5 | 7.33–2860 | 3.6–109 | 1.92–28.3 | 620–900 | 0–100 |
| pp.18–19 Pilbara PRM | 12 | 40.5–7980 | 10–194 | 1.43–3.77 | 230–400 | — |
| p.19 Pilbara IFM | 13 | 40.5–49600, **screen ≤10000** | 10–498 | .88–3.77 | 230–400 | — |
| p.19 Kimberley PRM | 17 | 29.6–44900 | 11.9–410, **screen ≤250** | .98–4.30 | 450–850 | — |
| p.19 Kimberley IFM | 17 | 29.6–44900, **screen ≤10000** | 11.9–410 | .98–4.30 | 450–850 | — |
| p.19 Mitchell Plateau PRM | 5 | 67.7–1730 | 16.1–113 | 1.85–10.3 | 1050–1420 | — |
| pp.19–20 Eastern Goldfields PRM | 1 | 59.0 (site only) | 11.5 | 5.71 | 255 | no defensible bounds |
| Gascoyne / unavailable IFMs | insufficient | no values inferred | — | — | — | — |

Screen tighter factor table nodes in bold, not source-published hard limits. Source IFM NW SEE in p.19 is +41.4/-29.3%, MR-IFM Table 2.1 +41.1/-29.3%; retain source discrepancy for review. MR-IFM also differs slightly in printed Wheatbelt highly-cleared lower percentage (p.18 -51.7%; website -51.1%). Do not build probabilistic error bands without verified statistical interpretation and independent datasets.

## Historical input and probability contract

- PRM requires original location-specific ARR1987 point IFD intensities at the exact source tc and ARI. PR #13 `ARR87Curve`, `qualify_arr87_curves`, `ARR87MasterInputs`, `qualify_arr87_master_inputs` and `normalize_ifd` own receipt/curve/point/node handling. A real constraint: `Event.duration_min` is an integer; source examples and computed tc are often fractional minutes. Coordinate exact continuous-duration interface on #9; no rounding to integer, fabricated curve, interpolation of modern AEP or local duplicate polynomial.
- Check authorised old BoM CDIRS archive/export, historic calculation-package raw receipts, or Book II §1/Vol.2 original maps (six design intensity masters at 1/12/72 h for 2/50 yr plus skew/F2/F50). Archived tool described by BoM, not verified live; request archival access/permissions via agency or local office. No project location submitted. Manually supplied historical values must include edition/printing, location/datum, source chart or receipt/hash, extraction procedure, exact event/duration, units, reviewer and date. Raw masters are not event intensities by themselves.
- All branches' sample qualification uses historical catchment MAR; A87 p.16 points to Vol.2 Fig.5.8. Some IFM equations directly depend on P. Obtain that original map/period and spatial averaging basis; don't replace with AGCD modern climatology, a station, or RFFE rainfall. PR #13 climatology qualification owns existing handoff. No new map digitisation or rainfall provider implementation in this PR.
- A modern BoM/ARR intensity remains separately labelled. The official transition guidance warns against combining new rainfall with ARR87 PRM; even equivalent-probability mapping cannot turn modern data into the historical quantile. No modern substitution branch.
- Source ARI in years is preserved. Example 2 yr has nominal 50% label but annual 50% AEP is not in general the same quantile for partial-series ARI (Poisson example ~39.35%). Source event series basis for each regional calibration still needs confirmation; do not assign a mathematical AEP conversion by default. Report annual AEP blank. 100-year requests blocked, not 1% or estimated zero. No PMF or hydrograph provided.

## Workbook discrepancies

Recovered LFS object and directly inspected RRM row 15, IFM row 16, FFs F39:J40; see PR #11 for full existing formula/cache audit. Findings:

- RRM B2 dropdown changes displayed ranges only; D15, E15:I15 are hardcoded Pilbara duration/coefficient and factors, including MIN(...,1). Selecting Arid Interior does not change these formulas. PRM C10 Goldfields reference and C2 Pilbara reference are different.
- RRM Q15:V15 uses one stored ARR87 polynomial panel (IFD C5:H11), not a qualified site-specific curve. W15:AA15 use rational equation while AB15 uses log fit from J15:P15 to generate 100-year output; I100 in V15 is not used. No published 100-year regional factor.
- IFM T16 implements Pilbara Q5. D16:H16 use FFs power-fit coefficients (F39:J40) rather than the source's node-by-node log-log interpolation; there is no Goldfields IFM equation. Q16/R16 apply ad hoc frequent-event ratios and X16 extrapolates 100-year. IFERROR hides missing/invalid inputs. All are review discrepancies, not source rules.
- Workbook Data Combine/Summary nominal event presentation and default method selection cannot prove probability equivalence or suitability. Preserve raw statuses and audit. Goldfields branch from F12 distinct from ARR87, and optional RFFP max is a workbook convention for two Pilbara Flavell methods, not ARR87 flow selection.

## Acceptance gates / recommended order

1. **First candidate: bounded Pilbara IFM**, source equation and node factors independently corroborated by MRWA and p.20 reference. No design IFD dependency, but require original MAR, physical domain, correct original edition/probability basis, source/coefficients rights, representative independent holdouts and engineering approval. Published p.20 example EAS outside sample; arithmetic is not applicability. Next consider SW Jarrah IFM (better source data but clearing/sample and reference printing still require approval). Prioritisation is a software engineering recommendation, not automatic method selection.
2. PRM variants remain held until exact tc historical rainfall handoff, acceptance and domain gates. Eastern Goldfields PRM has only one site/no validated domain; possible case-specific review only, no numerical runtime today. Missing Goldfields, Gascoyne, Mitchell IFM/regression recommendations cannot be enabled by input quality or user-provided formula.
3. Confirm independent original-source transcription and authorised data use, adequate comparable historical local validation, source provenance, class selection policy and uncertainty. Record dated reviewer approval in a separate bounded implementation PR; no run-time override or extrapolation flag. Where rejected, keep status blank and use site-specific FFA/routing or current RFFE subject to qualification.
4. Full-source integration with PRs #5/#13/#14/#20 only once schema/version and source event semantics accepted; no other active PR modified here. Ryan approval for merge/promotion.

Reference arithmetic checks, explicit test tolerances, exact commands and independent local validation procedure are in [work record](../work/issue-22-arr1987.md). No source PDF, actual project/worksheet row, coordinates or original rainfall coefficients committed.
