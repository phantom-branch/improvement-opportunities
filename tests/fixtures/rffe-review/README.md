# Synthetic RFFE interchange fixture

Every identifier, coordinate combination, geometry description, service marker, numerical estimate, date, region classification and receipt is fabricated for software testing. None represents a project, a service transaction or a validated flood estimate. Do not submit these coordinates or import these values into project work.

- `handoff/`: reduced PR #5 interchange files. Native order is longitude X, latitude Y, area in km²; EPSG:4326 is the declared contract, not proof of a GIS operation.
- Canonical request string (with float values) is `{"AreaKm2":120.0,"Catchment":"SYNTHETIC_A","CentroidX":118.5,"CentroidY":-23.5,"OutletX":118.6,"OutletY":-23.4}`. SHA-256 is independently calculated from this literal: `2ae1719ee498853e6ab4b23d0738cabc98e355d6d9a8820a70d96f68dcbb7c67`.
- `capture/`: invented HTML structure exercises the inspected Ryan parser's assignment names; invented column names are **not** a claimed current service schema. Artificial receipt hashes are calculated over the given bytes and canonical artificial POST fields. No third-party source or real response is redistributed.
- The six discharges are 10, 20, 30, 40, 50, 60 m³/s in descending AEP order (50, 20, 10, 5, 2, 1%); each lower bound is half the discharge and upper bound twice the discharge, by construction. No hydrological model or probabilistic claim. Equality is exact for these integer values.
- `example_candidate.csv`: generated example (line endings normalized to LF for repository review) from the portable run without upstream replay, not an independent oracle. Tests use the separately specified arithmetic above.
- Mutation tests exercise absent, invalid, inconsistent and stale evidence, exclusions and threshold edges. A generated in-test fixture uses the independently observed 2016 v1 response field names and exact six native-to-UI label pairs with the same invented discharge values; it is not a real capture. Refer to [the work record](../../../docs/work/issue-6-rffe-qualification.md) for the independent historical published-table check and actual PR #5 interop.

These small original fixtures are supplied for the incubation repository's review purposes. There is no assertion of licence to redistribute actual Ryan source, ARR images, HTML or model data.
