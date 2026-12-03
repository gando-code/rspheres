# Validation and 120-day roadmap

## Current check and first falsifier

The versioned baseline is exploratory. The generator, score threshold and 800-attempt budget are in the repository; the resampled intervals are conditional on identical synthetic cases. The fallback to a separated viewpoint without family scoring increased true alerts but also false alerts. The 25% relative miss target with no higher false alert count was not met. Identical synthetic seeds support reproduction; a trusted independent party should keep the next realistic holdout inaccessible until design freeze.

| Time | Work | Exit condition |
|---|---|---|
| Days 1–10 | Agree on a partner, data licenses, effect deadlines, observable schema and duplicate-detection policy. Confirm real public data access. | Independent reviewer signs off on scope, calibration plan and a coverage map. Stop the live-data track if rights or access fail. |
| Days 11–30 | Build labeled replay using realistic geometry, weather, cadence, selection effects and photometric sensitivity. Simulate same-cost changes to optical coverage and separated IR coverage. | Frozen dataset manifest and arm definitions. Split by date, physical family, and geometry so the same family cannot appear in both sets. |
| Days 31–60 | Execute a blinded four-arm experiment and an independent reproduction. Apply thresholds chosen on calibration, not holdout. Stratify by lead time and geometry. | ≥25% relative miss reduction at fixed observer workload, no increased false alerts, paired 95% interval excludes zero gain. Report absolute counts, denominators, abstentions and uncertainty in each stratum. |
| Days 61–90 | If pass, conduct a scoped partner replay or observer dry run. In parallel test one recovery capability with tabletop and an independent site. | Partner verifies time gained, usable observations, and quality of the recovery exercise. |
| Days 91–120 | Publish review record, assign maintenance of code and data, and document transfer to the relevant institution. | Reproducible tagged package and decision memo. If the gate fails, publish why, remove unsupported performance claims, and restrict future work to the failure mode evidenced by the test. |

## Experiment analysis plan

- Primary comparison is independent optical tracking vs a separated view at equivalent committed follow-ups; family features form an independent factor.
- Both the missed actionable-impact fraction and false-alert workload count against the acceptance gate.
- Bootstrap by event family or shared observing night where correlated. Report conditional intervals and dependence on priors separately.
- Treat synthetic injections and observed events as distinct populations. Real impact probabilities require calibrated populations and observation selection.
- Reference lines can include a positive-control train (Shoemaker–Levy 9), an interstellar object (3I/ATLAS), and out-of-family false matches. None establishes a present danger to Earth.
- Log failed cases, such as inadequate action windows, unavailable data, co-located sensors, aliasing, and insufficient external reviewer capacity.
