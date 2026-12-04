# December 4, 2026 · Observed replay controls and profile identifiability

Affected capabilities **01 (sunward observation), 02 (fragment association), and 08 (extended mass)**. This is a research and validation record.

## 01 · Start the catalog replay with a public moving-object control

Rubin released its TAP-based Prompt Products Database on November 30, 2026. The December 1 documentation reports that the difference-image catalogs are available. The public catalog contents are served through the Rubin Science Platform. Rubin's Minor Planet Center (MPC) submissions are openly accessible, with station code `X05`. The general prompt visit, difference and template images and the visit metadata and visit-source tables remain unavailable through this release. The December 1 LINCC public HATS snapshot explicitly lacked Solar System tables. [Rubin release](https://prompt-products.lsst.io/) · [Access and rights](https://prompt-products.lsst.io/access/index.html) · [LINCC snapshot](https://www.rubin.community/t/prompt-processing-database-ppdb-in-hats-format-readable-with-lsdb/13034)

I retrieved an ADES 2022 response for **2026 ED138** from the official MPC service and counted **151 total rows, including 30 at X05**. Those 30 range from **2026-03-04 09:33:14.740 UTC** to **2026-07-11 07:21:14.542 UTC**. Of those, 29 supplied both `rmsra` and `rmsdec`. The count matches Rubin's published 30 reported observations. The raw response SHA-256 was `fd9232492a04302a6966b48c5d6699b068bb1eb6c661e9933fcf0e1eeffaab4b`. The catalog can change as MPC receives or corrects observations. Rubin's associated images and visit metadata are a separate release restricted to Rubin data rights holders. [MPC API](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/get-obs/) · [Rubin 2026 ED138 provenance and access](https://prompt-products.lsst.io/products/2026-ED138/index.html)

**Benchmark change for the next pilot.** Use 2026 ED138 as an ingestion, timestamp, uncertainty and replay-order control, with station lineage preserved and a missing-uncertainty flag. It is a trans-Neptunian object. Use [Rubin's public 3I/ATLAS stamps](https://zenodo.org/records/19244429) as a separate known-location hyperbolic ingest control. The stamps were centered using a known ephemeris and carry commissioning image limitations. Estimate detection completeness, observing cadence and sunward loss only from documented exposure footprints, image injection or a survey simulator with a stated selection function. A collection of successful MPC detections supplies no denominator for those quantities. Release study results with input timestamps, station codes, raw checksums, data rights and the accounting of unavailable measurements. [Rubin 3I/ATLAS documentation](https://prompt-products.lsst.io/products/3i-atlas/index.html)

Reproduction of the public archive check, using the documented GET with JSON body:

```python
from collections import Counter
from hashlib import sha256
import json
from urllib.request import Request, urlopen

for designation in ("2026 ED138", "C/2025 K1"):
    body = json.dumps({
        "desigs": [designation],
        "output_format": ["ADES_DF"],
        "ades_version": "2022",
    }).encode()
    req = Request("https://data.minorplanetcenter.net/api/get-obs",
                  data=body, method="GET", headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=30) as response:
        raw = response.read(8_000_001)
    if len(raw) > 8_000_000:
        raise ValueError("response exceeds expected size")
    rows = json.loads(raw)[0]["ADES_DF"]
    counts = Counter(row["stn"] for row in rows)
    print(designation, len(rows), counts["X05"], sha256(raw).hexdigest())
```

## 02 · Add C/2025 K1 (ATLAS) as a second fragment positive control

Luu and Jewitt's *Astronomical Journal* article was indexed with a November 25, 2026 publication date. Its author text reports fading consistent with radiation pressure clearing dust, and a trailing fragment with an estimated separation speed near **4.2 m/s**, visible in the January 16, 2026 and later profiles. Treat that speed as a case-specific observation-model check. Bodewits et al.'s earlier HST/STIS work (program **18135**, Table 1) resolves a hierarchical split across November 8–10, 2025, while some fragments were blended in ground data. Their inferred photometric outbursts lagged breakup by roughly one to three days. The cause of fragmentation remains uncertain. [Luu and Jewitt journal DOI](https://doi.org/10.3847/1538-3881/aeb7db) · [Author text](https://arxiv.org/abs/2610.34558) · [Bodewits et al.](https://arxiv.org/abs/2511.19707) · [ESA/Hubble annotated epochs](https://esahubble.org/images/heic2606b/)

I separately retrieved **2,826 MPC rows** for the bare K1 designation, with **zero X05 rows** in that response (SHA-256 `c2ef8dcc5112a06fce5d4de39f40e1fe25fee32c4d8bd2185f84286e341206cf`). This check establishes catalog access for the designation. The Hubble frames and the paper's fragment labels are the proposed association reference. I did not remeasure those frames or the separation speed.

**Benchmark change for the next pilot.** Retain Shoemaker–Levy 9 as the Jovian impact-train reference. Add K1 as a resolved-to-blended near-Sun breakup control. Obtain the three Table 1 STIS epochs by program and exposure, freeze the fragment identities from the paper, and keep the last epoch hidden for evaluation. Compare a baseline linking tracklets independently with a common-parent model that allows secondary splitting, extended dust, missed components and delayed brightening. Use the two earlier epochs for fits, then score held-out association, merge/split errors, and time to confirmation at fixed follow-up workload. Inject unrelated or blended lookalikes separately. This single control tests failure modes and abstention. Evaluating the project-wide 25% warning-performance gate still requires a broader held-out sample. Use synthetic Earth-crossing cases for impact-outcome stress tests.

## 08 · Make “profile unresolved” an explicit benchmark outcome

Profumo and Chakrabarti's November 19 preprint distinguishes a possible pulsar-timing mass concentration from an interior-profile measurement. Existing tracers in their candidate analysis lie outside the tidal radius. An independent analysis by Wang et al. reports no significant excess under its models. This evidence motivates a new identifiability control. The disputed Galactic candidate supplies neither a measurement of the RSpheres 1-solar-mass / 100-AU fiducial nor a flyby rate. [November analysis, Sections II and X](https://arxiv.org/abs/2611.25359) · [Independent timing analysis](https://arxiv.org/abs/2603.26196)

**Executed analytic control.** For a spherically symmetric uniform core and a point mass sharing center and total mass, compare the inward acceleration magnitude in units of GM/R² at two radii measured in core radii. The test difference is the finite change in radial acceleration magnitude on one ray, with the same pair of radii for both models.

```python
def acceleration(x, uniform):
    return x if uniform and x < 1 else 1 / x**2

for inner, outer in ((2, 4), (0.25, 0.5)):
    changes = [acceleration(outer, model) - acceleration(inner, model)
               for model in (False, True)]
    print(inner, outer, changes)
```

The exterior pair gave `[-0.1875, -0.1875]`. The interior pair gave `[-12.0, 0.25]`. The first is an exact Newtonian exterior degeneracy. The second demonstrates separation in an ideal noiseless geometry.

**Proposed acceptance change.** In the multi-baseline replay, label all-exterior matched spherical cases as **profile unresolved** and score confident profile identification on those cases as an error. Score the existing 90% detection target at fixed false-alert budget separately. Test profile recovery only where interior geometry or a genuinely independent observable provides discriminating information. Include clock and navigation residuals and shared geometry in the simulation before interpreting sensitivity in real ranging data. The fiducial tidal-scale screen remains a scale calculation.

## Review disposition and checks

Recent search results for **03** (stellar encounters), **04** (atmospheric recovery), **05** (durable dust dimming), **06** (binary planet exchange), **07** (stellar collision coupling), **09** (nearby sustained X-ray irradiation), and **10** (causal horizons and shell compactness) did not establish changes to the corresponding project benchmarks in this review. Crossref's X-ray instrument and medical beam results and the earlier black-hole star–disk paper fall outside the capability estimands. NASA's announcement targets a ROSES-27 release by January 2027. I did not verify a newly opened relevant element. [NASA ROSES-27 notice](https://science.nasa.gov/researchers/solicitations/roses-2025/nasa-prepares-roses-27-to-advance-american-science-and-leadership-in-space/)

The six tests passed. I ran `python3 -m rspheres --date 2026-12-04 --vary-stress-by-date --research --output outputs/editorial-2026-12-04.json`. All ten threat screens, recovery stress cases and metadata queries completed. The fixed-seed four-arm replay exactly matched the December 3 report. The benchmark changes above are proposed observational and identifiability tests, and the existing benchmark parameters remain as scoped. Direct catalog checks and the analytic control ran successfully. Pixel-level replay and calibrated sensitivity have yet to be exercised.
