# December 13, 2026 · Gaia encounter selection and unresolved stellar motion

Affected capability **03** (paired stellar encounters and Oort Cloud injection). The December 5 review used Gliese 710 as a release-to-release propagation control. A newly reviewed Gaia DR4 encounter study adds two cases that exercise different failures in the proposed catalog holdout. [December 5 control](2026-12-05-gaia-dr4-controls.md) · [Taylor, Research Notes of the AAS, §§2–3 and Table 1](https://doi.org/10.3847/2515-5172/aeccdb)

## Published limits and executed catalog check

- **HD 7977 has unresolved center-of-mass motion.** The new analysis holds the DR3 radial velocity fixed and reports integrated median distances of **0.042 pc** with DR3 astrometry and **0.62 pc** with DR4 astrometry, with respective 5th–95th percentile ranges of **0.012–0.089 pc** and **0.58–0.67 pc**. Gaia DR4 has no radial velocity for this star. The paper reports possible companion effects and leaves the encounter distance undetermined. I independently retrieved both release rows for source **510911618569239040**. The vector proper motion changed by **0.603 mas/year**, DR4 RUWE is **2.379**, and DR3 reports **+26.756 km/s**. These checks verify the input change and missing velocity. They do not diagnose a companion or recover the system's barycentric motion. [Study results](https://iopscience.iop.org/article/10.3847/2515-5172/aeccdb/meta) · [Earlier HD 7977 astrometry](https://rua.ua.es/dspace/bitstream/10045/145544/1/Dybczynski_etal_2024_A%26A.pdf)
- **HD 32816 crosses the catalog selection cut when the Galactic potential changes.** For **3228991219548947328**, Taylor gives integrated medians of **0.42, 0.29 and 1.21 pc** for MWPotential2014, McMillan and the Bailer-Jones potential, respectively. A 1 pc cutoff therefore changes the label across the tested potentials. The paper's vetted DR4 sample has 27 Grade A/B candidates with median distance below 1 pc in its reference potential. Seven exceed that distance in at least one tested potential. These are sample selection results. They supply no event frequency for the repository's paired configuration. [Paper, Table 1 and §3](https://iopscience.iop.org/article/10.3847/2515-5172/aeccdb/meta)
- **Gliese 710 remains the stable input comparison.** The paper reports **0.0527 pc** in about **1.28 Myr**, with a **0.0514–0.0540 pc** central 90% interval in its reference fit. The same source ID was used in the December 5 check. [Paper, §3](https://iopscience.iop.org/article/10.3847/2515-5172/aeccdb/meta)

I recalculated straight-line closest passage from the six current ESA TAP rows, with input provenance recorded per star and release. Values below are uncorrected central values. The DR4 HD 7977 column uses the DR3 line-of-sight velocity as a labeled sensitivity input. The other calculations use each release's own catalog velocity. No full covariance, coordinate-frame correction, Galactic integration or Oort Cloud evolution was run here. [ESA Gaia DR4 documentation](https://gea.esac.esa.int/archive/documentation/GDR4/)

| Star | DR3 distance | DR4 distance | Interpretation for the holdout |
|---|---:|---:|---|
| HD 7977 | 0.146592 pc | 0.472067 pc, conditional on DR3 velocity | The central-value check crosses the repository's 0.20 pc scenario ceiling when only the astrometry changes. Use a missing-velocity and unresolved-center-of-mass test. |
| HD 32816 | 5.902621 pc | 5.157452 pc | The DR4 straight-line value exceeds 1 pc, although the reference integrated value is 0.42 pc. A 1 pc straight-line prefilter would discard this test case. |
| Gliese 710 | 0.051255 pc | 0.052288 pc | Use as a small-shift positive control for catalog ingestion and units. |

## Proposed held-out validation gate

1. Declare **eligible**, **outside**, and **indeterminate** outcomes for catalog encounters. A missing or suspect center-of-mass velocity stays indeterminate, including in the denominator. Keep conditional cross-release imputations in a sensitivity arm and record their provenance. Use HD 7977 to test abstention and avoid ranking it as a confirmed near encounter.
2. Pin the catalog release, source IDs, covariance, radial-velocity provenance and Galactic model settings. Include Gliese 710 and HD 32816 as holdouts. Replay the study's 10 pc rectilinear prefilter on the supplied cases before integrating. Score the 1 pc selection in all three potentials and preserve disagreement. Keep that catalog prefilter and selection threshold separate from RSpheres' 0.05–0.20 pc synthetic scenario range.
3. Use the same initial comet sample and fixed observer budget in the one-encounter, independent-encounter and paired-encounter arms. Report injection recall both for accepted inputs and under the indeterminate-input sensitivity arms. Keep the existing 10-percentage-point target for the specified ensemble. None of the three catalog controls establishes an observed close pair or a comet-injection rate. [Capability catalog](../02-capabilities.md)

## Reproduction

Run this with Python 3 against the public ESA TAP service. For an offline replay, pass a directory containing `gaiadr3.csv` and `gaiadr4.csv` downloaded with the same queries. The captured response hashes were `7e65194ce3713905a11d65292560e63b4233caf77c739ac1ba132bf13a9e7573` and `e14049933a8aa538192663be9ccc3cdadb747a605a711ad81b99e0bc81201c3b`, respectively. The initial direct retrieval succeeded. An immediate DR4 repeat returned HTTP 503, so I executed the deterministic calculation on the captured responses. Ordering or archive changes can alter response hashes.

```python
from csv import DictReader
from hashlib import sha256
from math import hypot, pi
from pathlib import Path
import sys
from urllib.parse import urlencode
from urllib.request import urlopen

service = "https://gea.esac.esa.int/tap-server/tap/sync"
names = {
    "510911618569239040": "HD 7977",
    "4270814637616488064": "Gliese 710",
    "3228991219548947328": "HD 32816",
}
fields = ("source_id, ref_epoch, ra, dec, parallax, pmra, pmdec, "
          "radial_velocity, radial_velocity_error, ruwe")
pc_km = 149_597_870.7 * 648_000 / pi
seconds_per_myr = 365.25 * 86_400 * 1_000_000


def load(release):
    query = (f"SELECT {fields} FROM {release}.gaia_source "
             f"WHERE source_id IN ({','.join(names)})")
    params = urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query})
    if len(sys.argv) == 2:
        raw = (Path(sys.argv[1]) / f"{release}.csv").read_bytes()
    else:
        with urlopen(service + "?" + params, timeout=24) as response:
            raw = response.read(100_001)
    if len(raw) > 100_000:
        raise ValueError("unexpected Gaia response size")
    rows = list(DictReader(raw.decode().splitlines()))
    by_id = {row["source_id"]: row for row in rows}
    assert len(rows) == len(names) and by_id.keys() == names.keys()
    print(release, sha256(raw).hexdigest())
    return by_id


def linear_passage(row, radial_speed):
    distance = 1000 / float(row["parallax"])
    tangential_speed = 4.74047 * distance / 1000 * hypot(float(row["pmra"]), float(row["pmdec"]))
    speed = hypot(radial_speed, tangential_speed)
    closest_pc = distance * tangential_speed / speed
    epoch_delta_myr = -distance * pc_km * radial_speed / (speed**2 * seconds_per_myr)
    return closest_pc, epoch_delta_myr


dr3, dr4 = map(load, ("gaiadr3", "gaiadr4"))
for source_id, name in names.items():
    first, second = dr3[source_id], dr4[source_id]
    delta_pm = hypot(float(second["pmra"]) - float(first["pmra"]),
                     float(second["pmdec"]) - float(first["pmdec"]))
    print(name, "vector proper-motion difference, mas/yr", round(delta_pm, 6))
    for release, row in (("DR3", first), ("DR4", second)):
        measured_rv = row["radial_velocity"]
        if measured_rv:
            speed = float(measured_rv)
            provenance = "catalog RV"
        else:
            speed = float(first["radial_velocity"])
            provenance = "DR3 RV used conditionally"
        distance, time = linear_passage(row, speed)
        print(release, "RV field", repr(measured_rv), provenance, "RUWE", row["ruwe"],
              f"{distance:.6f} pc, {time:+.6f} Myr")
```

## Review disposition

I started with the [December 13 workflow report](https://github.com/gando-code/rspheres/blob/3a448b05ba964d93eaa8eae37eafaaa3b4885972/reports/latest.json) and the [December 12 editorial note](2026-12-12-comet-pair-astrometry.md). The ten literature queries completed. The 02 and 06 DOI candidates are already documented. The 09 list contains one previously reviewed X-ray binary study and two papers outside the exposure benchmark. The December 13 MPC feed still lists PGC001 with six observations across 0.25 days, so it adds no new faint-object arc to the December 12 result. Primary-source checks established no further material change for 01–02 or 04–10, or an applicable sponsorship route.

All six tests passed. The offline run with `python3 -m rspheres --date 2026-12-13 --vary-stress-by-date --output outputs/editorial-2026-12-13.json` exactly reproduced the ten threat benchmarks and ten recovery cases, reference cases, stress seed and follow-up benchmark. The public catalog retrieval and straight-line calculations were executed. The source study's integrated fits and the injection-recall replay remain to be independently run for the proposed validation.
