# Work item — optional Pilbara RFFP workbook-convention comparison

- Issue: [#18](https://github.com/phantom-branch/improvement-opportunities/issues/18), assigned 3 December 2026 (AWST); review candidate, not engineering accepted.
- Base: current public main `2df01c8a1a97341e50eb3283ca559bf3ada18cee`.
  Branch: `feat/issue-18-pilbara-rffp-comparison`. Independent companion to
  [PR #5](https://github.com/phantom-branch/improvement-opportunities/pull/5)
  and [PR #16](https://github.com/phantom-branch/improvement-opportunities/pull/16);
  no inherited PR #5 code changes, no shared files, no simultaneous schema changes.
- Owned: `src/improvement_opportunities/regional_flow_comparison/`,
  `tests/regional_flow_comparison/`, [usage](../tools/regional-flow-comparison.md)
  and this record. Coordinate #4, #6–10; integrate only after accepted contracts.
- Existing-tool review: rechecked current improvement-opportunities main and
  active regional-flow PRs. Ryan Tools repository search returned no matching
  RFFP Flavell implementation (not proof of absence); established Excel workbook
  convention and existing source-row workflow in PRs #5/#16 are reused.
  No upstream code copied, no alternate parser for external services, no numerical
  regression implementation or additional dependencies.
- Public-source method facts, synthetic expected values and local synthetic
  integration only. No project information, historical workbook outputs or
  private validation evidence is part of this change.

## Method / engineering decisions

See [usage and methodology](../tools/regional-flow-comparison.md) for source
locators, exact public workbook hash, source ARI basis, units, supported
manifest contract, selection and blocking behaviour. Using a separate companion
avoids disruption to the validated calculation engine and parallel PRs. Supporting
one pinned offline version is intentional; future changes require contract review.
No automatic design recommendation, eligibility expansion, recalculation or
source adoption. A manifest establishes file consistency, not authenticity.
The comparison propagates child warnings and marks QA unverified; integration
with the future structured catchment/engineering review and reporting remains
an explicit gate rather than a fabricated approval.

## Actual validation (3 December 2026)

Linux Python 3.12.16, Ruff 0.16.6, pytest 9.2.0, Pyright 1.1.414, build 1.6.1.
Isolated development environment; editable checkout installed with no runtime
dependency additions.

| Evidence | Basis | Outcome |
| --- | --- | --- |
| Synthetic literal comparison | Six explicit hand-selected synthetic event maxima and controller IDs, including exact tie and unequal flows at identical integer display precision | Exact equality; no reliance on copied regression outputs |
| Eligibility and integrity | Missing child, malformed/missing trace, nonfinite/nonpositive flow, status/eligibility, mismatched AEP/source/trace/input snapshot, duplicate and foreign identity, manifest count/hash mismatch | No invented maximum; rejected or unavailable as applicable |
| Output and warnings | Formula-sensitive text, no overwrite or source-local writes, engineering-hold warning preservation, nonmonotonic diagnostic without repair, deterministic replay | Passed |
| Actual upstream synthetic integration | Clean PR #5 head `cf0d2c33d722a2b35d146565d16908239f6b4159`, existing synthetic fixture; compare both source rows to diagnostic | 42 rows: 18 diagnostic maxima exactly equal to eligible input maxima, 24 unavailable; second comparison byte-identical; original outputs unmodified |
| Whole applicable suite | `REGIONAL_FLOW_PR5_CHECKOUT=<pinned-checkout> python -m pytest -q` (environment set to verified checkout) | 29 passed, zero skips |
| Code checks | `python -m ruff format --check .`, `python -m ruff check .`, `python -m pyright --pythonpath <isolated-interpreter>` | Passed; zero type errors/warnings |
| Package build | `python -m build --no-isolation` | sdist and wheel built |

The optional integration test skips if the pinned checkout is not provided;
portable synthetic tests do not need PR #5 or any network connection. The
same-input selector expects full-precision float equality of row/trace discharge
within a single source run, and compares child AEPs exactly after parsing
(with 1e-12 percentage-point allowance when testing the source expression).
These are numerical checks, not hydrological accuracy tolerances.

## Closeout and promotion

Implementation and local synthetic verification complete. Hosted Windows/Python
3.11 CI and owner/engineering review are separate. Engineer-run native Excel
acceptance, representative authorised project review, physical applicability,
input provenance and data rights remain pending. Keep issue open; ship only
after Ryan approval and integration review. No merge, release or production
promotion undertaken.
