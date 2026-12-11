# December 11, 2026 · Rubin orbit replay and active-coma controls

Affected capabilities **01** (independent observation and follow-up) and **02** (fragment association).

## 01 · Test the follow-up value of a recovered single trail

The new Rubin Early Data Preview 2 preprint used known-object ephemerides to select 523 cutouts, visually identified 190 trails, and retained **148 previously unreported measurements of 112 near-Earth objects** for orbit analysis after matching and excluding previously submitted or unusable observations. The authors compared orbit-fit 3σ on-sky uncertainty **80 hours after observation** with and without the recovered measurement. The study used existing ephemerides and retrospective cutouts. It supplies an orbit-recovery comparison under those conditions. Blind discovery completeness and real-time warning lead time require different denominators and information about when the observations could actually be used. [Chow et al. v1, §§II–IV and Table 1](https://arxiv.org/html/2612.15651v1)

I parsed Table 1, converted all numeric uncertainties to arcseconds and reproduced the count of measurements. Among **89 objects with numeric fits on both sides**, **64** have a smaller tabulated uncertainty, **24** have the same rounded value and **one** has a larger value. The median relative reduction was **7.4%** and **18 of 89** decreased by at least half. Of the remaining 23 objects, **four** gained a numeric fit where the baseline had none. The other 19 still lacked a numeric fit in the comparison. These results use rounded values and selected objects. They come from the published covariance summaries without a new orbit fit or a check of their coverage.

| Orbit replay case | Before | After | Proposed use |
|---|---:|---:|---|
| 2025 VD24 | 46 arcmin | 4.5 arcsec | Large-gain case. Test whether the reduction survives a historical data cutoff. |
| 2025 OP1 | 5.7 arcsec | 6.4 arcsec | Adverse case. Test for residual conflicts and prevent automatic promotion based only on the addition of a measurement. |
| Objects without a numeric fit | No finite paired estimate | Depends on the case | Score orbit availability separately and retain the denominator. |

**Proposed gate.** Add a retrospective follow-up arm to the matched-workload experiment. Pin Table 1 and register the two named cases before tuning. Replay using archived orbit inputs available at each historical decision time, validating observation receipt and image access separately. If those timestamps cannot be reconstructed, label that case retrospective. Compare the existing arc against an arc with one extra trail using the paper's 0.2 arcsec astrometric floor as one setting. Score 80-hour sky uncertainty, held-out positional error and fit availability. Stratify results by initial arc and trail length. For image replay check access to Early DP2 via Rubin Science Platform first. The public MPC X05 records can establish catalog provenance for reported measurements. They do not supply missing Rubin images or the unreported measurements without another source. The speed-stratified Euclid detection control is a separate part of the benchmark. [Rubin data access](https://rubinobservatory.org/for-scientists/data-products/recent-data-releases) · [Early DP2](https://dp2.lsst.io/) · [Euclid control](2026-12-10-euclid-tracklets-and-observation-controls.md)

## 02 · Test whether asymmetric comet activity triggers false links

A new *Astronomy & Astrophysics* Letter fits Hubble and six ZTF epochs of 3I/ATLAS with dust-dynamical models. Its tested isotropic models failed to match both the observed sunward structure and the asymmetric near-nucleus contours. A rotating anisotropic source gave the preferred fit. That is an observation-backed morphology comparison under the authors' adopted model. It supplies no fragment labels or absolute photocentre bias for the images, which the authors aligned on the photocentre. I checked Appendix A and verified that the STScI program 17830 visit report lists two archived WFC3/UVIS visits on July 21, 2025. I did not download or reprocess the frames. [Authors' full text, Appendix A and Figs. 3–4](https://arxiv.org/html/2612.16048v1) · [STScI program 17830 visit status](https://www.stsci.edu/hst-program-info/visits/?program=17830)

**Proposed gate.** Seed the existing fragment replay with a one-nucleus anisotropic-dust null, with structure informed by the HST epoch and the later ZTF sequence. Retain an isotropic coma as a simpler null and C/2025 K1 as the resolved split control. Use simulated injected nucleus positions and match the seeing, pixel scale and exposure for each instrument rather than treating image brightness peaks as astrometric truth. Tune on the first three ZTF epochs and reserve the final three for validation. At the same follow-up budget, report false splits, centroid residuals and true splits recovered. For the provisional GSC6055/PGC001 pair, the December 11 MPC snapshot still gives PGC001 six observations over 0.25 days. The extra GSC6055 observations alone do not resolve the association. [MPC live candidate feed](https://minorplanetcenter.net/Extended_Files/neocp.json) · [Existing provisional control](2026-12-10-euclid-tracklets-and-observation-controls.md)

## Reproduction and scope

This Python 3 check reads the pinned preprint version's HTML table and the live HST visit status. The preprint HTML returned SHA-256 `31c1fa0b2576b60a32dd25d5b029212d40d7cd8e338704c3d7a4964f52a177c7`. The HTML publisher may change the serialization.

```python
from collections import Counter
from hashlib import sha256
from html import unescape
import re
from statistics import median
from urllib.request import urlopen

url = "https://arxiv.org/html/2612.15651v1"
with urlopen(url, timeout=20) as response:
    raw = response.read(800_001)
if len(raw) > 800_000:
    raise ValueError("unexpected preprint HTML size")

table = re.search(r'<table id="S3\.T1\.2"[^>]*>(.*?)</table>', raw.decode(), re.S)[1]
rows = []
for row in re.findall(r'<tr\b[^>]*>(.*?)</tr>', table, re.S)[2:]:
    cells = [unescape(re.sub(r"<[^>]+>", "", cell)).strip()
             for cell in re.findall(r'<t[dh]\b[^>]*>(.*?)</t[dh]>', row, re.S)]
    assert len(cells) == 7
    rows.append(cells)

def arcseconds(value):
    match = re.fullmatch(r'([\d,.]+)\s*([″′°])', value)
    if match:
        return float(match[1].replace(",", "")) * {"″": 1, "′": 60, "°": 3600}[match[2]]
    assert value in {"undisc.", "no orbit"}
    return None


print("preprint SHA-256", sha256(raw).hexdigest())
assert len({row[0] for row in rows}) == len(rows) == 112
assert sum(int(row[2]) for row in rows) == 148
paired, statuses = [], Counter()
for name, _, _, _, _, old, new in rows:
    before, after = arcseconds(old), arcseconds(new)
    if before is None or after is None:
        statuses[(old if before is None else "numeric",
                  new if after is None else "numeric")] += 1
    else:
        paired.append((name, before, after))

deltas = [(1 - after / before, name, before, after) for name, before, after in paired]
print("paired, lower, same, higher",
      len(deltas), sum(f > 0 for f,*_ in deltas), sum(f == 0 for f,*_ in deltas),
      sum(f < 0 for f,*_ in deltas))
print("non-numeric before or after:", dict(statuses))
print("median relative reduction:", median(f for f,*_ in deltas))
print(">= 10% and >= 50%:", sum(after <= 0.9 * before for _, before, after in paired),
      sum(after <= 0.5 * before for _, before, after in paired))
print("largest relative reductions:", sorted(deltas, reverse=True)[:5])
print("increased tabulated uncertainties:", [row for row in deltas if row[0] < 0])

url = "https://www.stsci.edu/hst-program-info/visits/?program=17830"
with urlopen(url, timeout=20) as response:
    visit_html = response.read(300_001)
if len(visit_html) > 300_000:
    raise ValueError("unexpected HST visit-status page size")
for row in re.findall(r"<tr\b[^>]*>(.*?)</tr>", visit_html.decode(), re.S | re.I):
    if "3I-ATLAS" in row and "Jul 21, 2025" in row:
        cells = re.findall(r"<td\b[^>]*>(.*?)</td>", row, re.S | re.I)
        print([" ".join(unescape(re.sub(r"<[^>]+>", " ", cell)).split())
               for cell in cells])

```

The [December 11 daily report](https://github.com/gando-code/rspheres/blob/5b75fd7212f54f0f4137566caa0f118c066b3a5d/reports/latest.json) and [December 10 editorial note](2026-12-10-euclid-tracklets-and-observation-controls.md) were reviewed first. All ten metadata queries completed. The recurring 02 and 06 candidates are already covered. The new 09 candidate reports model-dependent spectral structure from a Galactic X-ray binary outburst and gives no calibrated beam duty cycle or new 30-day exposure constraint. Other primary-source checks did not establish a material change to capabilities 03–10 or to a sponsorship route. [X-ray preprint](https://arxiv.org/abs/2612.08751) · [NASA ROSES status](https://science.nasa.gov/astrophysics/programs/physics-of-the-cosmos/community/current-roses-remains-open-next-roses-in-late-2026/)

All six tests passed. The offline run with `python3 -m rspheres --date 2026-12-11 --vary-stress-by-date --output outputs/editorial-2026-12-11.json` reproduced the published ten threat benchmarks, ten recovery cases, stress seed, reference cases and follow-up benchmark exactly. The orbit and morphology replays described above are proposals. The observed inputs and table arithmetic were checked separately.
