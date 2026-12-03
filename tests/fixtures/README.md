# Reference fixtures

Use small synthetic or explicitly redistributable fixtures. Keep each fixture and its provenance under a unique task-specific path. Do not append every fixture to this shared README or introduce global test fixtures unless cross-task reuse justifies coordinated changes. Do not commit client/project files, credentials or restricted reference data.

For each nontrivial fixture record source and version, acquisition or derivation, redistribution terms, units, transformations, independently established expected values, numerical tolerance rationale and relevant software version. Retain enough information for another engineer to reproduce the expected result without running the implementation under test.

Add known-defect regression fixtures and clean controls where appropriate. Do not regenerate expected results from the implementation solely to achieve passing tests. Small hand-derived examples may document their derivation directly in the test.
