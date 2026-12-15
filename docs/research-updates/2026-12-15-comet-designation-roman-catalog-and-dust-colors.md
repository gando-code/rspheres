# December 15, 2026 · Comet designation, Roman coverage, and dust colors

Affected capabilities **02** (fragment association), **05** (dust attenuation), and **06** (planetary-mass lens classification).

## 02 · Promote the brighter object's identity and reserve later nights for testing

The MPC issued **MPEC 2026-X258** for **C/2026 X2 (Liao-Gao)**. I retrieved the circular and the confirmed object's ADES 2022 rows. Seven December 8 observations from the earlier GSC6055 fixture match the confirmed archive exactly on station, time, right ascension and declination. The confirmed archive returned **100 distinct observations across 20 stations**. The circular cites **96 observations used** for its published orbit. I did not identify the fitted subset. The provisional API returned **14 distinct PGC001 observations across five station codes** on December 8, 10 and 11. The first and last timestamps span **3.038 days**. The separate confirmation list displayed ten rows over 3.04 days. The two endpoints use separate snapshots or inclusion rules, and I verified no row mapping for that count difference. [MPC circular](https://minorplanetcenter.net/mpec/K26/K26XP8.html) · [Confirmed ADES API](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/get-obs/) · [Provisional ADES API](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/get-obs-neocp/) · [Previous relative-astrometry check](2026-12-12-comet-pair-astrometry.md)

Two **U94** records on December 10 match on both timestamp and reported 360 s exposure duration for the bright and faint objects. I calculated offsets of **366.33 arcsec at 203.99°** and **364.53 arcsec at 202.82°**, position angle measured east of north. The earlier bracketed comparison on December 8 gave 341.83–343.81 arcsec. The samples use different stations and timing methods. Frame identity, photocentre drift and cross-station systematics remain unverified, so the angular difference by itself supplies no physical separation speed or common parent.

**Proposed gate.** Replace the provisional alias for the brighter object in future replays and retain the previous raw identifiers for provenance. Fit relative astrometry using the December 8 block. Reserve December 10 and 11 as chronological holdouts, report position errors and uncertainty by station, and separate exact-time pairings from interpolated ones. Validate shared-frame provenance before interpreting the U94 offset difference. Keep the classification of PGC001 and any common parentage with C/2026 X2, C/2026 W1, or C/1739 K1 unresolved. A longer arc makes the holdout possible.

## 05 · Add a partial-covering alternative to the spectral extinction test

The new Gaia DR4 **420785642573832576** analysis uses Gaia, ZTF, ATLAS and NEOWISE photometry of a four-month eclipse. The authors report that both a mixed grain population and partly opaque covering plus reddening can explain key color ratios. I downloaded the authors' pinned fit summary and verified the two distinct estimates of W1-to-r optical-depth ratio. The directly matched photometry gives **0.485**, while the smooth time-profile fit gives **0.662**, about **36.5%** higher. At an illustrative common **0.50 mag** dimming in r, applying those ratios gives **80.0% versus 73.7%** direct transmission in W1, using the magnitude-flux relation. This check uses the published fitted ratios and does not reprocess images, refit light curves or estimate sunlight available to plants. [Preprint, §§4–6 and Data Availability](https://arxiv.org/html/2612.21476v1) · [Pinned fit summary](https://github.com/guillochon/gaia-eclipse-420/blob/c5c392b6fa73b7341eebd5b936eeb00d19fc8c2c/data/grain_fit.json)

**Proposed gate.** Extend the dust replay to compare wavelength-dependent extinction through a uniform screen with partial covering by opaque structure and diffuse extinction. Use the authors' matched-time optical and W1 samples for a retrospective control. Hold out epochs and fit gray and chromatic contributions separately. Require an identifiable geometry or report a range of optical and photosynthetically active fluxes at the same fitted light loss. Use the earlier Stardust check for grain and opacity sensitivity. No Solar System dust persistence, screen mass, or crop response is inferred from the distant eclipse. [December 14 opacity check](2026-12-14-companion-completeness-and-dust-opacity.md)

## 06 · Use released Roman source coverage to distinguish gaps from missed sources

The new shared-risk Roman Galactic Bulge commissioning catalog provides about **57.5 million unique sources** and over **190 million photometric and astrometric measurements** in the authors' reduction. I retrieved the release metadata, README and F146 footprint file from Zenodo **24993197**. Both file MD5 digests match the release. The footprint contains **108 polygons with 128 vertices each**, one per combination of **six fields** and **18 WFI detectors**, with a five-pixel inset. The README documents per-band coverage fields in the matched catalog and flux averages in the single-filter catalogs. I did not download the multi-gigabyte source tables or run image injections. The published footprint is a spatial mask. It does not provide the per-exposure timestamps needed for a light-curve replay. [Terry et al., commissioning catalog and data availability](https://arxiv.org/html/2612.19240v1) · [Zenodo release](https://doi.org/10.5281/zenodo.24993197) · [STScI commissioning data](https://archive.stsci.edu/blog/2026/12-Dec/roman-release.html)

**Proposed gate.** Freeze the release version and a source sample by field, detector, magnitude and crowding. Use footprint and per-band coverage fields to distinguish uncovered positions from covered positions without usable photometry. Pair the sample with the actual Level 2 exposure timestamps and quality masks before generating light curves. Inject matched isolated, faint-host and binary-planet cases and record coverage, recovery and abstention by field. This establishes a public input for the Roman Cycle 2 pilot. The earlier 12.1-minute design comparison and the exposure-level recovery test retain their stated roles. [Earlier Roman cadence test](2026-12-08-roman-microlensing-selection.md) · [Commissioning visits and Cycle 2 route](2026-12-09-pulsar-timing-and-roman-commissioning.md)

## Reproduction

Save the ADES 2022 `ADES_DF` response for `C/2026 X2` from the confirmed MPC endpoint as `X2.json` and the provisional response for `PGC001` as `PGC001.json`. Use the documented GET JSON bodies with `desigs` and `trksubs` respectively. Save the [Zenodo README](https://zenodo.org/api/records/24993197/files/ReadMe.txt/content) as `roman-readme.txt`, the [F146 footprint](https://zenodo.org/api/records/24993197/files/CAT.F146.footprints.npz/content) as `roman-footprints.npz`, and the [pinned dust data](https://raw.githubusercontent.com/guillochon/gaia-eclipse-420/c5c392b6fa73b7341eebd5b936eeb00d19fc8c2c/data/grain_fit.json) as `grain_fit.json`. Run the following from that directory with Python 3 and NumPy. The two MPC snapshot SHA-256 digests were `ca4879ceab764f980c61e8a304c2f4eaf98026150722cf4509e256585ad4aa04` and `b1c2d9c7b3f449cc746730c08f8e14342b7ea5c7e6431e3a1a32eab83ffdc6d5`. The payload and digests can change when MPC adds observations or assigns designations.

```python
from collections import Counter
from datetime import datetime
from hashlib import md5, sha256
import json
from math import atan2, cos, degrees, hypot, radians
from pathlib import Path

import numpy as np


def observation_rows(path):
    raw = Path(path).read_bytes()
    rows = json.loads(raw)[0]["ADES_DF"]
    assert len({row["obsid"] for row in rows}) == len(rows)
    times = [datetime.fromisoformat(row["obstime"]) for row in rows]
    print(path, sha256(raw).hexdigest(), len(rows),
          Counter(row["obstime"][:10] for row in rows),
          len({row["stn"] for row in rows}), (max(times) - min(times)).total_seconds() / 86400)
    return rows


bright = observation_rows("X2.json")
faint = observation_rows("PGC001.json")
u94_bright = {row["obstime"]: row for row in bright if row["stn"] == "U94"}
for small in faint:
    if small["stn"] != "U94" or small["obstime"] not in u94_bright:
        continue
    large = u94_bright[small["obstime"]]
    dec = float(small["dec"])
    east = 3600 * (float(small["ra"]) - float(large["ra"])) * cos(radians(dec))
    north = 3600 * (dec - float(large["dec"]))
    print(small["obstime"], small["exp"], large["exp"],
          hypot(east, north), degrees(atan2(east, north)) % 360)

for name in ("roman-readme.txt", "roman-footprints.npz"):
    print(name, md5(Path(name).read_bytes()).hexdigest())
with np.load("roman-footprints.npz", allow_pickle=False) as footprint:
    assert footprint["ra"].shape == footprint["dec"].shape == (108, 128)
    assert len({(str(field), int(det)) for field, det in
                zip(footprint["field"], footprint["det"])}) == 108
    assert set(map(str, footprint["field"])) == set("123456")
    assert set(map(int, footprint["det"])) == set(range(1, 19))
    print("Roman", footprint["ra"].shape, float(footprint["inset"]))

raw = Path("grain_fit.json").read_bytes()
fit = json.loads(raw)
direct = fit["observed"]["W1"][0]
smooth = fit["observed_extra"]["toy_model_k_W1_biased"][0]
print("dust file SHA-256", sha256(raw).hexdigest())
print("W1 ratio", direct, smooth)
for ratio in (direct, smooth):
    print("W1 transmission at 0.50 mag in r", 10 ** (-0.4 * 0.50 * ratio))
```

## Review disposition

I read the [December 15 workflow report](https://github.com/gando-code/rspheres/blob/1339a685c62d3bcee58087b9acfafc19eafc1e4c/reports/latest.json) and [December 14 editorial note](2026-12-14-companion-completeness-and-dust-opacity.md) first. The ten bibliographic queries completed. The new 08 polarimetric-microlensing DOI was confirmed in Crossref, and I could not verify the proceedings text. The other DOI candidates had been reviewed. The current Vulcanoid preprint provides a preliminary ground test and design scenarios. Its idealized limiting magnitudes and population assumptions supply no calibrated independent-view performance for 01. Other primary-source screening established no material changes to 01, 03–04 or 07–10 and no new applicable sponsorship deadline. [Vulcanoid preprint](https://arxiv.org/abs/2612.19809) · [08 Crossref record](https://api.crossref.org/works/10.22323/1.540.0070)

All six tests passed. The offline December 15 run exactly matched the ten threat benchmarks, ten recovery cases, stress seed, reference cases and follow-up benchmark. The extra source checks and arithmetic above were executed. The orbit, extinction and light-curve replays remain proposed.
