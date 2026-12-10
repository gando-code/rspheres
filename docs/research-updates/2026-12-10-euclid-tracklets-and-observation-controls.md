# December 10, 2026 · Euclid tracklet performance and observation controls

Affected capabilities **01** (independent observation), **02** (fragment association), and **09** (X-ray observation and exposure reconstruction).

## 01 · Replace a pooled optical comparison with speed-stratified replay

The Euclid Ecliptic Survey team's preprint reports 16,292 tracklets from 149 visits. In its completeness sample, 11,181 of 12,744 predicted tracklets were recovered, or 87.7%. The sample required known objects with sufficiently accurate predictions and three or more usable trails in a visit. At predicted Johnson V magnitude, the fitted 50% recovery point was **24.02 ± 0.06** overall, **24.14 ± 0.09** at apparent speeds up to 33 arcsec/hour, **24.00 ± 0.14** at 33–50 arcsec/hour, and **23.32 ± 0.05** above 50 arcsec/hour. Uncertainties came from resampling entire objects and are conditional on the data and fit. The surveyed fields were at approximately **95° solar elongation**. This calibrates a visible-light test under these observing conditions. Coverage near the Sun and performance of an additional infrared viewpoint require different data. [Euclid consortium preprint, §§3.2–3.3 and 4](https://arxiv.org/pdf/2612.13845v1) · [ESA DR1-Foundation documentation](https://euclid.esac.esa.int/dr/dr1/expsup/)

**Executed checks.** Evaluating the authors' pooled logistic curve at V = 23.32 gives **74.62%**, about **24.62 percentage points** above the fitted recovery of 50% for the fast bin at that magnitude. The fast and slow 50% points differ by 0.82 mag, or a brightness factor of **2.13**. At 50 arcsec/hour, omitting the paper's **9.64 s** long-VIS-exposure start-up correction contributes **134 mas** of along-track error in constant-rate motion. The correction is tied to Euclid's VIS configuration in this analysis. The authors report 35 mas along-track and 13 mas cross-track repeatability for individual streaks after correcting timing. Repeatability and systematic timing offsets are separate quantities. I checked the paper's denominators, formula and timing convention and reproduced the arithmetic. I did not reduce images, recreate catalog matches, or refit a completeness curve. The article says the detection results are intended for CDS on acceptance and identifies the public DR1 inputs.

**Proposed gate.** Recreate the paper's per-visit opportunity mask using DR1 pointing and detector geometry, three usable exposures and the prediction quality cut in §3.2. Preserve image-header timestamps, exposure duration and VIS-specific timing corrections. Split entire objects across calibration and evaluation. Compare pooled and speed-stratified missed-tracklet and false-track rates at equal follow-up workload, with explicit categories for quadrant edges, bright-star spikes, and unmatched associations. Then stress-test Roman's ecliptic experiment separately using its own masks and timing model. Retain the matched-budget target for independent follow-up. This Euclid control evaluates the optical arm and supplies no joint performance estimate. [Roman commissioning control](2026-12-09-pulsar-timing-and-roman-commissioning.md)

## 02 · Reserve GSC6055 and PGC001 as an unresolved association

The BAA Comet Section published a December 9 report with Peter Carson's December 8 imaging of **GSC6055** and a dim, diffuse, apparently co-moving object, **PGC001**. A December 10 pull of the MPC live candidate feed returned **61 observations over 4.98 days** for GSC6055 and **6 over 0.25 days** for PGC001. Their last-update strings were **Dec. 10.72 UT** and **Dec. 9.46 UT**, respectively. These are confirmation-list metadata and can change. From the rounded angular elements in the BAA report, I computed pole separations of **0.60°** between GSC6055 and C/2026 W1 and **0.53°** between GSC6055 and C/1739 K1. No comparable orbit for PGC001 was verified. Neither angular similarity nor apparent co-motion establishes common parentage. This review used reported imaging and catalog metadata, with no independent image reduction or orbit determination. [BAA observation report and imaging](https://britastro.org/section_news_item/multiple-comet-fragments-associated-with-c-1739-k1-zanotta) · [MPC candidate feed](https://minorplanetcenter.net/Extended_Files/neocp.json)

**Proposed gate.** Add the provisional pair as a blinded **association unresolved** control next to the independently imaged C/2025 K1 positive control. Freeze astrometry and source frames by designation, first availability time and station. Compare an independent-orbit baseline with a shared-parent model including photocentre bias. Use whole-night or station holdouts when they exist and treat the lack of a usable holdout as an abstention. Score overconfident historical links as errors in this unresolved control. Revisit the labels after published designations, longer arcs and a dynamical comparison. [Existing K1 and W1 controls](2026-12-07-orbit-provenance-and-exposure-windows.md)

## 09 · Add a source-attribution and aliasing control

A new preprint reanalyzes **97 NICER** and **49 contemporaneous Swift/XRT** observations of NGC 300 ULX-1 from 2018. The authors model NICER background with SCORPEON and a separate contribution from the nearby NGC 300 X-1. The reported roughly **50–60 day** feature depends on weighting and model. The best periods shift to **40–50 days** without error weighting, and the high-cadence baseline spans only about three times the nominal period. The authors treat the periodicity as tentative. I checked the methods and periodogram discussion in the paper. An independent reduction of spectra and periodograms remains pending. [Wilson and Guillot, §§2 and 4.4](https://arxiv.org/html/2612.14061v1) · [HEASARC SCORPEON documentation](https://heasarc.gsfc.nasa.gov/docs/nicer/analysis_threads/scorpeon-overview/)

**Proposed gate.** Add an observation-only null fixture based on §2's 2018 windows before interpreting any rolling 30-day exposure reconstruction. Pin the observation IDs, response and background versions, and energy bands. Use source plus SCORPEON background plus the nearby-source spectral template as one arm, and an intentionally omitted-contaminant baseline as the comparison. Inject an aperiodic dimming curve and a modulated curve on the same timestamps. Evaluate weighted and unweighted fits, same-mask false periodicity and recovered 30-day band fluence. Permit a period-based extrapolation only after a predeclared recovery and false-period test with cross-instrument checks. This tentative period is a test of attribution and aliasing and supplies no physical duty-cycle input. [Existing rolling-window test](2026-12-07-orbit-provenance-and-exposure-windows.md)

## Reproduction

This script reproduces the arithmetic and reads the mutable MPC list. The captured response SHA-256 was `880d2a701015fee5e5bdb0e2cdd8fb933af4a8135e5e402a5e1cb5d199697d97`. If temporary designations change, keep the catalog update time and snapshot identity instead of treating absence as evidence against an association.

```python
from hashlib import sha256
import json
from math import acos, cos, degrees, exp, log, radians, sin
from urllib.request import urlopen

# Euclid paper, section 3.2, equation 10.
plateau, width, v50 = 0.96, 0.60, 24.02
midpoint = v50 - width * log(2 * plateau - 1)
def completeness(magnitude):
    return plateau / (1 + exp((magnitude - midpoint) / width))
assert abs(completeness(v50) - 0.5) < 1e-12
print("Euclid eligible matched fraction", 11181 / 12744)
print("Euclid pooled recovery at fast-bin V50", completeness(23.32))
print("Fast to slow V50 brightness ratio", 10**(0.4 * (24.14 - 23.32)))
print("VIS delay at 50 arcsec/h in mas", 50 * 9.64 * 1000 / 3600)

# BAA's J2000 inclinations and ascending nodes in degrees.
poles = {
    "C/1739 K1": (124.3, 211.0),
    "C/2026 W1": (123.9, 211.6),
    "GSC6055": (124.5, 211.6),
}
def pole_separation(first, second):
    i1, node1 = map(radians, poles[first])
    i2, node2 = map(radians, poles[second])
    cosine = cos(i1)*cos(i2) + sin(i1)*sin(i2)*cos(node1 - node2)
    return degrees(acos(max(-1, min(1, cosine))))
for pair in (("C/2026 W1", "GSC6055"), ("C/1739 K1", "GSC6055")):
    print(pair, pole_separation(*pair))

# The live feed is mutable and may retire temporary designations.
with urlopen("https://minorplanetcenter.net/Extended_Files/neocp.json", timeout=20) as response:
    raw = response.read(500_001)
if len(raw) > 500_000:
    raise ValueError("unexpected MPC feed size")
print("MPC SHA-256", sha256(raw).hexdigest())
index = {row["Temp_Desig"]: row for row in json.loads(raw)}
for designation in ("GSC6055", "PGC001"):
    row = index.get(designation)
    print(designation, "not in snapshot" if row is None
          else (row["NObs"], row["Arc"], row["Updated"]))
```

## Review disposition

I started with the [December 10 automated report](https://github.com/gando-code/rspheres/blob/4e648bd2596689b7d7bbec329d768d0ffeb56e12/reports/latest.json) and [December 9 editorial note](2026-12-09-pulsar-timing-and-roman-commissioning.md). Crossref returned a known 02 candidate and rate-limited the third query. Its remaining omissions provide no literature verdict. Direct mission, observatory and primary publication checks covered all ten topics. I found no additional verified change for 03–08 and 10, or a new applicable sponsorship change. The new Orion work concerns exomoon candidates and atmospheric escape in a young cluster. The recent photon-shell analysis concerns static Einstein–Vlasov solutions. Neither establishes the conditions required for the repository's corresponding encounter, Earth atmospheric recovery, or ingoing-shell cases.

All six unit tests passed. The offline December 10 run with `python3 -m rspheres --date 2026-12-10 --vary-stress-by-date --output outputs/editorial-2026-12-10.json` exactly reproduced all ten threat and recovery outputs, reference cases, stress seed and the follow-up benchmark. Only the arithmetic and source checks above were executed for the new validation proposals.
