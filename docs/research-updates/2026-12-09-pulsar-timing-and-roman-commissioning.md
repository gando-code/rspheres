# December 9, 2026 · Pulsar timing and Roman commissioning controls

Affected capabilities **01** (independent observation), **06** (planetary-mass lens classification), and **08** (extended-mass detection).

## 08 · Add a local moving-mass timing null and a domain check

Williams, Woan and Gray's December 8 preprint analyzes 52 pulsars from International Pulsar Timing Array DR2, Combination B, and reports no evidence of a common Solar System barycentre jerk, the time derivative of its acceleration. In the joint noise and signal fit, the **95% upper limit for the median sky direction is 3.2 × 10⁻²² m/s³**. The best and worst directions give **1.6 × 10⁻²²** and **5.2 × 10⁻²² m/s³**. The fixed-noise fit gives **2.8 × 10⁻²² m/s³** at the median direction. The paper's **0.14 pc** result uses a **one-solar-mass point source approaching radially at 100 km/s** and the median direction. Its separate detection experiment and directional coverage have their own assumptions. I checked equations (3), (4) and (7), the data selection, and Tables 1, 4, 5 and 7 in the preprint and verified that Combination B is listed in the consortium's public archive. I did not reproduce the real timing fit. [Preprint v1](https://arxiv.org/html/2612.13556v1) · [IPTA data releases](https://ipta4gw.org/data-release/) · [IPTA DR2 files](https://gitlab.com/IPTA/DR2/-/tree/96a7c69c)

**Executed check.** Applying the radial point-source formula to the published directional jerk limits gives **0.178, 0.141 and 0.120 pc** for the best, median and worst directions, respectively. I also independently sampled isotropic velocity orientations and pulsar sightlines for the paper's Table 1 setup. For a continuous, uniformly weighted 20-year window, subtracting the best-fit quadratic from the cubic geometric delay gives an RMS of |n·j| T³/(120 c √7). The synthetic 5th, 50th and 95th percentiles are **29, 287 and 646 ns**, of the same order as the authors' geometric-delay check. This calculation uses ideal sampling and only the geometric term. It does not estimate an instrument noise floor. The fractional jerk-change indicator 3vT/D is **0.044** at 0.14 pc. At **100 AU**, using that same illustrative speed and span, the indicator is **12.66**. The small-change approximation fails there. Keep the repository's 100-AU tidal scale separate from any timing exclusion.

**Proposed gate.** Pin DR2 Combination B, release hash, clock files, DE436 and the paper's 52-pulsar selection before a replay. Fit the per-pulsar spin model and compare an array-wide cubic projected as a dipole against clock monopoles, ephemeris residuals, intrinsic spin and dispersion-measure noise, and a correlated gravitational-wave background. Hold out PSR J1857+0943 and J1939+2134 separately. Calibrate false positives on null injections and report completeness by direction, noise model and schedule. Retain the existing ranging target and report timing evidence separately. Require the assumed jerk variation over the observing span to be below a declared tolerance before using constant-jerk templates. Use a time-dependent forward model for faster or closer passages in the benchmark. Distances require mass and velocity assumptions. Spherical profiles with matched masses and identical exterior geometry retain the existing **profile unresolved** outcome. [Existing identifiability gate](2026-12-04-observed-replay-controls.md) · [Gaia compact-lens control](2026-12-05-gaia-dr4-controls.md)

## 01 and 06 · Use the newly public Roman visits in instrument tests

MAST opened the Roman commissioning archive on December 8. Its public visit manifests provide real instrument metadata for two tests that previously depended on simulations or other instruments. I downloaded both CSVs, verified unique visit IDs, and computed the counts and timing summaries below. Pixel-level products and per-exposure timestamps have yet to be tested. [MAST release](https://archive.stsci.edu/blog/2026/12-Dec/roman-release.html) · [STScI dataset definitions and caveats](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets/high-cadence-time-series-datasets)

| Capability | Verified visit metadata | Proposed change |
|---|---|---|
| **01** | Dataset K, PID **1083**. Three visits, with manifest multiplicities of 24 F146, 48 F106 and 48 F158 exposures. The program also contains unrelated observations. | Select the three Dataset K visit IDs before downloading individual exposures. Preserve times, filters, pointing and data quality. Test masked moving-source recovery with held-out position and speed injections. Report completeness versus flux and motion plus false tracks per unit footprint. STScI documents that these visits were undithered, before focus adjustment and affected by an attitude oscillation. This field exercises an infrared pipeline. An independent sunward detection benchmark still needs matched viewing geometry and suitable optical and infrared data. |
| **06** | Dataset J, PID **1054**. **42** visits on September 15–16 and **90** on September 29–30. There are **30** and **66** F146-containing visits, respectively. In a 0.06° cluster around each epoch's first F146 WFI center, the median visit-start gaps are **19.93 min** across 5 visits and **34.75 min** across 11 visits. | Keep the ideal 12.1-minute design case and add observed timestamp, pointing and quality-mask controls. Use each visit's constituent exposure timestamps and the detector footprints at a fixed sky coordinate before injecting light curves. Test the epochs separately because guiding, alignment and dithering differ. The center-cluster gaps are a diagnostic of the visit manifests. They do not measure cadence at a specific star or imply survey completeness. |

**Sponsorship path for 06.** Pin the commissioning inputs and use one small recovered-injection pilot to decide whether to scope a **Roman Cycle 2 General Investigator Analysis** proposal on Wide Field Instrument microlensing completeness and host/companion ambiguity. The call opened November 18 and was reconfirmed in the December 8 mission update. Public commissioning time series now provide an instrument-specific starting point. The deadline is **February 24, 2027, 5 p.m. Pacific**. The call funds Roman-relevant analysis, including theoretical work, through eligible U.S.-affiliated investigators and includes industry affiliations. A PI at a non-U.S. institution needs a U.S.-based Co-PI. Awards are contingent on funds and are expected no earlier than January 2028. Cycle 2 accepts Analysis proposals only. Applicant-specific eligibility and recovery performance remain unverified. [Mission update](https://roman-docs.stsci.edu/roman-news-hub) · [Cycle 2 call and submission rules](https://roman-docs.ipac.caltech.edu/roman-proposals-home/cycle-2-call-for-proposals/) · [Funding and compute rules](https://roman-docs.ipac.caltech.edu/roman-proposals-home/cycle-2-call-for-proposals/funding-and-compute-support)

## Reproduction

Run this with Python 3. The manifest SHA-256 values in this snapshot were J **8b9c64a07b10fad91812200a7c45e44789b4d32e1797be6bf56535760fbfc009** and K **ad448e91bfcb7c7b6e5579e232b6ece3b968b96f7108496eb38386901721403d**. If the archive files are revised, record the new hashes before comparing results.

```python
from collections import Counter, defaultdict
from csv import DictReader
from datetime import datetime
from hashlib import sha256
from math import cos, hypot, pi, radians, sqrt
from random import Random
from statistics import median
from urllib.request import urlopen

AU = 149_597_870_700
PC = AU * 648000 / pi
GM_SUN = 1.3271244e20
LIGHT = 299_792_458
SPEED = 100_000
SPAN = 20 * 365.25 * 86400

for limit in (1.6e-22, 3.2e-22, 5.2e-22):
    print("jerk limit and radial pc", limit, (2 * GM_SUN * SPEED / limit) ** (1/3) / PC)
for distance in (0.14 * PC, 100 * AU):
    print("distance in AU and fractional-change estimate", distance / AU, 3 * SPEED * SPAN / distance)

rng = Random(20261209)
scale_ns = 1e9 * GM_SUN * SPEED / (0.14 * PC)**3 * SPAN**3 / (120 * LIGHT * sqrt(7))
amplitudes = sorted(scale_ns * sqrt(1 + 3 * rng.uniform(-1, 1)**2) * rng.random()
                    for _ in range(100_000))
print("geometric post-fit RMS quantiles in ns", *(round(amplitudes[k]) for k in (4999, 49999, 94999)))

links = {
    "J": "https://roman-docs.stsci.edu/files/278176851/278176862/1/1796739026472/visits_J.csv",
    "K": "https://roman-docs.stsci.edu/files/278176941/278176954/1/1796739031902/visits_K.csv",
}
for label, url in links.items():
    with urlopen(url, timeout=20) as response:
        raw = response.read(250_001)
    if len(raw) > 250_000:
        raise ValueError("unexpected visit manifest size")
    rows = list(DictReader(raw.decode("utf-8-sig").splitlines()))
    assert len(rows) == len({row["visit_id"] for row in rows})
    print(label, len(rows), sha256(raw).hexdigest())
    groups = defaultdict(list)
    for row in rows:
        groups[row["car_execution"]].append(row)
    for execution, visits in sorted(groups.items()):
        counts = Counter(r["filters"] for r in visits)
        print(execution, len(visits), dict(sorted(counts.items())))
        f146 = sorted((r for r in visits if "F146" in r["filters"]), key=lambda r: r["start_utc"])
        if label != "J":
            continue
        origin = f146[0]
        ra0, dec0 = float(origin["wfi_cen_ra"]), float(origin["wfi_cen_dec"])
        close = [
            datetime.fromisoformat(r["start_utc"])
            for r in f146
            if hypot((float(r["wfi_cen_ra"]) - ra0) * cos(radians(dec0)),
                     float(r["wfi_cen_dec"]) - dec0) <= 0.06
        ]
        gaps = [(end - start).total_seconds() / 60 for start, end in zip(close, close[1:])]
        print("J F146 center cluster, counts and gaps in minutes",
              origin["visit_id"], len(close), *(round(x, 2) for x in (min(gaps), median(gaps), max(gaps))))
```

## Review disposition

The [December 9 daily report](https://github.com/gando-code/rspheres/blob/e01e78249dd3b5779e09d00224269d8d3156c8d5/reports/latest.json) and [December 8 editorial note](2026-12-08-roman-microlensing-selection.md) were reviewed first. All ten bibliographic queries completed. The 02 and 06 DOI candidates are covered by previous notes. The 09 candidates concern an instrument method and clinical equipment. Primary-source screening established no additional material changes for 02–05, 07, 09 or 10. Recent white-dwarf disruption and subhalo lensing papers address different systems from the proposed stellar collision and local ranging benchmarks.

All six unit tests passed on the daily-report commit. Running `python3 -m rspheres --date 2026-12-09 --vary-stress-by-date --output outputs/editorial-2026-12-09.json` reproduced the ten threat and ten recovery outputs, reference cases, stress seed and four-arm follow-up benchmark in the daily report. The new timing calculation and Roman manifest check were executed. The timing re-fit, image injections and performance gates are proposed. Existing code, model inputs and numerical claims were kept as scoped.
