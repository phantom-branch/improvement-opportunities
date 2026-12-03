# Synthetic regional flow reference fixtures

No project data. All catchments are fabricated input combinations for numerical and failure-path testing; not estimates of any real location.

`benchmarks.csv` expected values were generated **before testing** from independent 40-digit Decimal evaluation of the original Flavell (2012) paper, DOI 10.7158/W11-865.2012.16.1, pp.5-7, equations 1-13.
- NODE: X = 1000 sqrt(2); F=2.5; direct Q20=570.309191675, scaled Q20=739.742556553. Use the Table 3/4 nodes for 1000 km².
- MIDPOINT: A = sqrt(100 × 1000); factor = geometric mean of the factors bracketing 100 and 1000 km² (workbook independently confirms logarithms on both axes). Use X=A sqrt(2), F=900/A. Direct/scaled Q20=543.454216310/682.232460577, respectively.
- DIRECT: A=100, L=26, S=5, LAT=23.74, LONG=116.61; F=6.76; direct/scaled Q20=42.262447698/31.856469204. Both branches are independently exercised.
- Reciprocal shape control: NODE with L=20 km gives raw F=0.4 and effective F=2.5; numerically identical to NODE, but outside the calibrated shape and length range. Requires explicit extrapolation opt-in.
- SMALL, MISSING_LENGTH, NOT_PILBARA, MISSING_SLOPE exercise explicit skip states.

Expected values rounded to 9 decimal places. Absolute 1e-7 m³/s (or relative 1e-10) allows rounding/float arithmetic, not a claim of hydrological precision. Public workbook cached comparison is an additional consistency check, not the oracle or a validation of either source method.
