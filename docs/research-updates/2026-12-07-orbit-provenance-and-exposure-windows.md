# December 7, 2026 · Comet orbit provenance and rolling X-ray exposure

Affected capabilities **01** (sunward observation), **02** (fragment association), and **09** (refuge exposure and re-entry). This note records observational controls and a synthetic check for the next validation round.

## 01–02 · Reserve C/2026 W1 as an ambiguous origin and morphology case

The [Minor Planet Center discovery circular](https://minorplanetcenter.net/mpec/K26/K26WH1.html) and [NASA/JPL orbit record](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=C%2F2026%20W1&cov=mat&full-prec=true) were retrieved directly. The November 30 MPC circular lists heliocentric osculating eccentricity **1.0075982**, perihelion distance **0.6732223 AU** and **93** fitted observations. On December 7, JPL SBDB solution **1** for SPK ID **1004153** returned **1.00801324**, eccentricity formal error **0.0012431**, **90** observations used and a covariance with labels `e, q, tp, node, peri, i`. Its element epoch is JD **2461367.5**. The two fits cover overlapping observation dates and cannot be counted as independent detections. Their eccentricities describe osculating solutions. Inferring a dynamical origin requires an inbound barycentric solution and sensitivity to model and observation choices. [JPL SBDB field definitions](https://ssd-api.jpl.nasa.gov/doc/sbdb.html) · [JPL orbit frame conventions](https://ssd.jpl.nasa.gov/orbits_doc.html)

The suggested connection to **C/1739 K1** stays unresolved. The JPL response for that designation was `SAO_2008`, with listed eccentricity **1.0** and no covariance supplied. This is a distinct archived solution rather than a reproduction of the revised historical fit discussed by observers. Do not assign a common-parent label based on similar perihelion distances or orbital orientations. On December 7 the BAA Comet Section described W1 as disintegrating and discussed a possible related discovery. Its image archive lists 15 records with exposures from November 21 to December 2. These reports and image entries supply evaluation targets. This review did not independently reduce the images or identify a fragment. [JPL historical record](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=C%2F1739%20K1&cov=mat&full-prec=true) · [BAA Comet Section update](https://people.ast.cam.ac.uk/~jds/index.html) · [BAA observer image archive](https://britastro.org/cometobs/2026w1/index.html)

### Executed data check

The MPC ADES API returned **97 distinct observation IDs across 22 station codes**. The first and last observation timestamps were 2026-11-19 23:39:24.480 UTC and 2026-11-29 05:11:12.768 UTC. The raw JSON response SHA-256 was `0b6042532ef17207657df328d1253ba9792f2a02147c995dfa02857082b2bae0`. The 97-row archive, 93-observation MPC fit and 90-observation JPL fit are separate counts. No mapping of fitted subsets to the available observation IDs was verified. [MPC observation API](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/get-obs/)

| Observation timestamps (UTC days) | Rows | Station codes | Rows with both coordinate RMS fields |
|---|---:|---:|---:|
| November 19–23 | 62 | 17 | 21 |
| November 24–25 | 21 | 7 | 4 |
| November 26–29 | 14 | 6 | 8 |

Five late station codes also appear in the early block. Only **two late observations** come from a station absent from that early block. This snapshot supports a chronological smoke test and a limited station holdout. Station identity alone does not establish independent acquisition or calibration. Current public archive contents and observation timestamps also do not establish when rows first became available to a live decision system.

### Proposed replay gate

- **01.** Use 3I/ATLAS as the established interstellar comparison and W1 as an **origin-unresolved** case. Require both the osculating fit and an inbound barycentric energy estimate under explicit epochs, covariance and activity assumptions. Refit after perturbing station weights and holding out whole nights. Report origin as unresolved when the available evidence cannot distinguish alternatives. Reconstruct receipt timestamps from dated releases or an archive snapshot before scoring warning time.
- **02.** Freeze the November 19–23 early block, use November 24–25 for sensitivity checks, and reserve November 26–29 for evaluation. Compare gravitational, activity-affected single-nucleus and fragment-aware models. Retain C/2025 K1 as the resolved positive split control. Use W1 to test whether photocenter or station effects cause false links. Compare temporal and station holdouts separately and leave missing uncertainties flagged. The two new-station observations cannot establish a station-independent performance rate.

## 09 · Compare exposures over the same duration as the refuge test

Brice et al.'s December 1 preprint reports **78.06 ± 0.05 days** of super-orbital modulation in a joint analysis of two high-flux epochs of **NGC 5907 ULX-1**, plus an extended low-flux interval and evidence for an intermediate state. Its data are from Swift/XRT. The proposed mechanism remains under study. The period provides an observed timing reference for a benchmark. It does not determine a beam duty cycle, the spectrum incident on Earth or a terrestrial exposure scenario. [Brice et al., §§2–3 and Data Availability](https://arxiv.org/abs/2612.02837) · [Earlier Swift detection](https://doi.org/10.3847/2041-8205/827/1/l13) · [Swift observation archive](https://www.swift.ac.uk/swift_live/)

The repository's capability 09 screen reports annual fluence using a duty-cycle factor. The refuge test lasts 30 days. I ran a **synthetic** comparison with the reported period for timing, a selected **20% duty cycle**, a constant on-state flux and zero off-state flux. A 30-day window at the same long-run mean carries **6.0 on-state-equivalent days**. The phase-resolved 30-day window spans **0–15.612 on-state-equivalent days**, so the maximum is **2.602 times** that mean-flux proxy. The pulse shape and duty cycle are test choices, separate from the source's measured light curve.

**Proposed refuge gate.** Preserve the annual-fluence calculation and add peak and phase-resolved rolling 30-day incident fluence, time above a declared instrument threshold, and coverage gaps. Exercise both a constant stream and clustered pulses with equal fluence over a full cycle. Use the Swift archive and the paper's Section 2 settings for a future case-specific light-curve replay. Keep upper limits and missed observing periods explicit. Reproduce the timing result before interpreting it. Biological dose or re-entry decisions would require energy-resolved data, atmospheric transmission, shielding and an authorized protocol. The synthetic check does not supply any of those.

## Reproduction

The code repeats the public ingestion check and the phase-window calculation. Live data can change. Record raw digests and solution identifiers on each run.

```python
from hashlib import sha256
from math import floor
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import json

body = json.dumps({
    "desigs": ["C/2026 W1"], "output_format": ["ADES_DF"], "ades_version": "2022",
}).encode()
request = Request("https://data.minorplanetcenter.net/api/get-obs", data=body,
                  headers={"Content-Type": "application/json"}, method="GET")
with urlopen(request, timeout=30) as response:
    raw = response.read(8_000_001)
if len(raw) > 8_000_000:
    raise ValueError("unexpected MPC response size")
a = json.loads(raw)[0]["ADES_DF"]
print(len(a), len({r["obsid"] for r in a}), len({r["stn"] for r in a}), sha256(raw).hexdigest())
cuts = ("2026-11-19", "2026-11-24", "2026-11-26", "2026-11-30")
stations = []
for lo, hi in zip(cuts, cuts[1:]):
    block = [r for r in a if lo <= r["obstime"][:10] < hi]
    stations.append({r["stn"] for r in block})
    print(lo, hi, len(block), len(stations[-1]),
          sum(r["rmsra"] is not None and r["rmsdec"] is not None for r in block))
print("late station codes absent in early block", sorted(stations[-1] - stations[0]))

query = urlencode({"sstr": "C/2026 W1", "cov": "mat", "full-prec": "true"})
with urlopen("https://ssd-api.jpl.nasa.gov/sbdb.api?" + query, timeout=20) as response:
    orbit = json.load(response)["orbit"]
e = next(el for el in orbit["elements"] if el["name"] == "e")
print(orbit["orbit_id"], orbit["epoch"], orbit["n_obs_used"], e["value"], e["sigma"])

period, duty, window = 78.06, 0.20, 30.0
on = period * duty

def on_time_before(t):
    cycles = floor(t / period)
    return cycles * on + min(t - cycles * period, on)

exposure = [on_time_before(k / 100 + window) - on_time_before(k / 100)
            for k in range(round(period * 100))]
print(min(exposure), max(exposure), window * duty, max(exposure) / (window * duty))
```

## Review disposition

All six tests passed. The December 7 offline run completed ten threat screens and ten recovery stress cases. Its fixed-seed four-arm replay matched the December 6 committed report. The source checks and new phase-window calculation were executed. Full orbit fitting, image reduction and the Swift light-curve replay remain proposed. This review found no additional benchmark change for capabilities 03–08 and 10. The December 6 report published with a rate limit after its first two bibliographic queries, and primary-source searches covered the remaining topics. No newly open applicable NASA announcement was verified. [NASA ROSES update](https://science.nasa.gov/researchers/solicitations/roses-2025/nasa-prepares-roses-27-to-advance-american-science-and-leadership-in-space/)
