# December 8, 2026 · Host ambiguity and cadence in microlensing

Affected capability **06**. This update adds an observation-side validation requirement for inferring whether a planetary-mass lens is isolated, has a stellar host, or has a planetary companion. The benchmark for a paired encounter near the Solar System still requires independent dynamical evidence.

## Verified observations and survey status

- **One observed comparison case with a constrained but unresolved host.** Ground-based and Gaia observations of **KMT-2024-BLG-0792/OGLE-2024-BLG-0516** gave a lens mass of **0.73 (+0.25/−0.15) Saturn masses**. Subsequent VLTI/GRAVITY observations found no luminous host out to **90 AU projected separation**. Accounting for correlated noise, the paper reports approximate **5σ** upper mass limits for a main-sequence host of **0.5 solar masses at 10 AU** and **0.6 solar masses at 90 AU** in the explored region. These limits depend on sky position, the assumed host luminosity and distance, and the earlier light-curve constraint on projected separation. A faint or more distant host can remain unresolved. The Crossref record for the December 8 report candidate lists December 8 as the online publication date in *Astronomy & Astrophysics*. The publisher page returned HTTP 403 during this review, so the numerical findings were checked in the authors' full text, §5 and Fig. 5. This review used the authors' reductions of the photometry and interferometry. [Discovery paper](https://doi.org/10.1126/science.adv9266) · [Authors' full text](https://arxiv.org/abs/2609.12743) · [Journal DOI](https://doi.org/10.1051/0004-6361/202663028) · [Crossref deposit](https://api.crossref.org/works/10.1051/0004-6361/202663028)
- **Roman commissioning images and an upcoming survey window.** NASA's December 7 release includes a commissioning mosaic of the Galactic center. STScI lists **February 12–April 24, 2027** as the provisional first high-cadence Galactic Bulge Time-Domain Survey window (**APT 1420**), including two days allocated to the Galactic Plane Survey. Use it to plan a pre-survey benchmark. This review verified the mission announcement and planned window. The sampling check below uses nominal design scenarios. NASA documents **12.1 minutes** in F146 at high cadence, **3 days** in its detailed low-cadence specification, and **5 days or faster** in the overview. The last two are treated as sensitivity cases. [NASA commissioning images](https://www.nasa.gov/news-release/nasa-releases-first-images-from-nancy-grace-roman-space-telescope/) · [STScI operations plan](https://roman-docs.stsci.edu/roman-community-defined-surveys/roman-observations-in-the-first-two-years-of-science-operations) · [NASA survey technical overview](https://science.nasa.gov/mission/roman-space-telescope/galactic-bulge-time-domain-survey-technical/)

## Executed sampling check

For perfectly periodic instantaneous observations, a feature of duration *T* with uniform arrival phase relative to cadence *c* has probability clamp(*T/c* − (*k* − 1), 0, 1) of receiving at least *k* visits during the feature. An illustrative **30-minute** anomaly gives the following within a continuous stretch of the stated cadence. The 30 minutes is a test input distinct from the Einstein crossing time. These percentages describe sampling geometry only. Estimating classification completeness would also require adequate signal-to-noise, observations of the baseline, and coverage of the relevant morphology.

| Observing interval | At least 1 sample | At least 3 samples |
|---|---:|---:|
| 12.1 min | 100.0000% | 47.9339% |
| 3 days | 0.6944% | 0.0000% |
| 5 days | 0.4167% | 0.0000% |

Run the following with Python 3. The phase grid independently checks the formula to within one phase bin.

```python
from math import floor

duration_min = 30.0
bins = 120_000
for cadence_min in (12.1, 3 * 1440, 5 * 1440):
    counts = [
        max(0, 1 + floor(duration_min / cadence_min - (i + 0.5) / bins))
        for i in range(bins)
    ]
    for minimum in (1, 3):
        exact = max(0.0, min(1.0, duration_min / cadence_min - (minimum - 1)))
        grid = sum(count >= minimum for count in counts) / bins
        assert abs(exact - grid) <= 1 / bins
        print(f"{cadence_min:g} min, >= {minimum}: {100 * exact:.4f}%")
```

## Proposed validation gate for 06

1. Use the GRAVITY case as an observed **host-unresolved** comparison. Store the event identifier, lens mass uncertainty, and separation-dependent stellar-host limits. Keep planetary-companion status separate. Evidence for two Jupiter-scale bodies on a near-Solar-System trajectory and a prior for their frequency would require separate data.
2. Freeze a small labeled synthetic holdout with finite-source isolated planets, planets with faint or wide stellar hosts, and binary-planet cases. Match the models on mass and signal-to-noise where practical. Pin the simulated data revision and file digests, record event IDs and random seed 20261208, and join the challenge's metadata and observation times to the light curves. Inspect available labels and provenance first and inject missing classes explicitly. Split entire simulated systems before resampling. Evaluate both the nominal cadences above and the available irregular timestamps, retaining fields, filter, gaps, and simultaneous observations for parallax where available. The challenge simulation is reusable and its submission deadlines have passed. Its anomalous-event selection and population weighting require care when interpreting denominators. [Roman project challenge files and tables](https://rges-pit.org/data-challenge/data/) · [Challenge dates](https://rges-pit.org/data-challenge/) · [STScI survey simulations](https://spacetelescope.github.io/roman_notebooks/notebooks/ccs_simulations/ccs_simulations.html)
3. Publish the confusion matrix, abstention counts, and binomial intervals by cadence and true class. Report binary-planet recall at a fixed budget of one false binary flag per 100 evaluated nonbinary controls. Retain **host unresolved** or **binary ambiguous** when coverage cannot distinguish the alternatives. Treat a case without usable coverage as an abstention and include it in the denominator. Lens classification, the mass-matched orbit-exchange test, and the 72-hour continuity exercise each require their own evidence.

## Review disposition

Reviewed the [December 8 daily report](https://github.com/gando-code/rspheres/blob/29ffd5a36aeaa718afbbefcf4d7291b98776b7d4/reports/latest.json) and [December 7 editorial note](2026-12-07-orbit-provenance-and-exposure-windows.md) before evaluating the report candidates. The ten bibliographic queries completed. The fragment candidate was already covered in earlier RSpheres work, and the two capability 09 candidates did not describe an astrophysical exposure change. Primary-source screening found no further material change for 01–05 or 07–10 and no newly open applicable sponsorship call was verified.

All six unit tests passed at the report commit. The offline December 8 run reproduced the ten threat benchmarks, recovery stress results, reference cases, stress seed, and follow-up benchmark exactly as JSON values. This comparison covers model outputs. It excludes runtime metadata and live literature retrieval. The cadence check above was executed. Light-curve injection, full likelihood fitting, and the resulting classification error rates remain untested.

```sh
python3 -m unittest discover -s tests -v
python3 -m rspheres --date 2026-12-08 --vary-stress-by-date --output outputs/editorial-2026-12-08.json
```
