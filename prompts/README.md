# Engineering review prompts

Run these Markdown instructions through Codex or another approved local agent against a specified project directory and bounded set of simulations or calculations. They are starter review procedures, not validated model checkers.

| Prompt | Focus |
| --- | --- |
| [Common review protocol](review-protocol.md) | Evidence, scope, severity, data safety and reporting. |
| [RORB model review](rorb-review.md) | Effective settings, model dependencies, rainfall and hydrological consistency. |
| [TUFLOW model review](tuflow-review.md) | Active control-file chains, scenarios, actual file/layer use and hydraulic consistency. |
| [Rainfall input review](rainfall-review.md) | Source design rainfall, storm generation, losses and model-applied rainfall. |
| [Regional method review](regional-method-review.md) | Method selection, regional applicability, coefficients, units and independent recalculation. |

Example invocation: Read AGENTS.md, prompts/review-protocol.md and prompts/tuflow-review.md. Review the project directory I specify for the nominated scenarios/events. Do not modify files or run simulations. Report confirmed defects, unverified assumptions, evidence and next checks.

Provide project root, model/software version, selected scenarios/events, expected files/settings, design criteria, and access to available logs and outputs. If essential context is missing, mark the relevant check unverified. Use appropriate existing deterministic tools before ad hoc parsing. Never send confidential project content to a public repository.

Before adopting a prompt as an office standard, trial it against an authorised or synthetic project with known defects and clean controls. Review missed defects, false positives and whether cited evidence supports each conclusion.
