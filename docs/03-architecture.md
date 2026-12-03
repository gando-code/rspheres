# Verification architecture

| Proposed predecessor | Executable replacement | Scaling path |
|---|---|---|
| RQRF-SE | A declared observation frame, clock, instrument lineage, score and uncertainty, followed by a causal-time gate. | Use native ADES/observatory packet fields and VOEvent where applicable. Add barycentric transformations with reference-ephemeris cross-checks. Introduce curved spacetime only where the estimand requires it. |
| MHE-RTT | Executable preconditions for finite data, distinct claimed origin, and room for decision and deployment. | Add a permissioned state machine with an append-only ledger. Make invariant tests exhaustive over finite alert states. If a formal proof becomes warranted, bind it to a trace or generated test fixture from the running system. |
| NMQC-TNS | Independent seeded forward models, analytic limits, paired ensemble comparisons and explicit memory variables. | Increase fidelity with held-out cases and convergence studies. Use process tensors only if measured quantum memory changes a validated observable. Use adaptive importance sampling only after checking proposal weights and population validity. |

## Data and inference boundaries

Synthetic observations use dimensionless scores, days on a model clock, and the `synthetic-projection-v1` frame. Distinct identifiers are a necessary provenance check. When actual data enter, require independent acquisition chains, transform epoch and time scale, maintain covariance, and record known cross-instrument error correlations. Build an immutable manifest carrying the content digest, retrieval date, access conditions, data rights and selection function.

Inputs flow through schema validation, observation likelihood or deterministic screen, held-out comparison, action-window calculation, and human review. A packet is never a public advisory. When expected data are absent, the record states unavailability and retains provenance for the completed parts of the run.

## Causal contracts and stress ranges

Usable window equals effect time less latest verified observation time, review delay and deployment delay. Modeled confirmation requires two instruments and two lineages. Observation independence and lead times must be tested in pilot data. All parameters are unit-labeled, and only a publication-backed observation model can upgrade a synthetic claim. Specific screens intentionally lower fidelity first. Examples are an impulse model for 06, an exponential memory state for 04, and spherical compactness for 10.

The recovery harness compares a common regional latent stress variable across sites with an independently redrawn condition. It exercises thresholds and sensitivity to common-mode failure. Reported fractions have no measured reliability interpretation. This version does not connect to operational controls.

## Reproduction and compute

The baseline prints the model seed, case digest, Python runtime and result schema. Keep the replay unchanged for regression checks and vary the separate stress seed by UTC date in scheduled runs. Scale the analytic model sweeps before purchasing compute. A production replay may need calibrated survey simulators and GPU/cluster code for synthetic images or atmospheric and stellar hydrodynamics. Require convergence versus a simpler baseline whenever a new solver is introduced.
