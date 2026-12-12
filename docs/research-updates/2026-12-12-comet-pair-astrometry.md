# December 12, 2026 · Same-station astrometry for the provisional comet pair

Affected capability **02** (fragment association). The earlier review used the confirmation list and the British Astronomical Association's imaging report. The MPC observation-level records now give RSpheres a case for testing whether a relative position is consistent across station codes and sensitive to timestamp handling. The available observations leave the pair's physical association and any link to C/1739 K1 unresolved.

## Verified observations

I retrieved the MPC ADES 2022 observation records for **GSC6055** and **PGC001** on December 12. The responses contained **80 distinct GSC6055 observation IDs across 16 station codes** and **six distinct PGC001 IDs across three station codes**. The six fainter-object observations were all on December 8 and span **5.918 hours**, with two each from **204**, **Z10** and **W05**. Each code also reported the brighter object that day. The separate confirmation list showed 77 and six observations when queried. Those counts are snapshots from different endpoints. The exact relationship between their row sets was not verified. Station codes and timestamps establish the grouping used here. Raw frames, stack membership and independent calibration were not verified. [MPC observation API](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/get-obs-neocp/) · [MPC live list](https://minorplanetcenter.net/Extended_Files/neocp.json) · [BAA imaging report](https://britastro.org/section_news_item/multiple-comet-fragments-associated-with-c-1739-k1-zanotta)

## Executed relative astrometry

For each PGC001 measurement, I used the two nearest same-station GSC6055 measurements from December 8 to estimate the brighter object's sky position at the fainter observation time. The check uses a local linear angular fit and a small-angle sky projection. Four times were bracketed. The other two needed extrapolation by **3.74** and **3.30 minutes** beyond the last used bright observation from that station. No observations from different station codes were mixed when computing a difference.

| Time selection | Pairs | Separation range | Position angle east of north |
|---|---:|---:|---:|
| Bracketed only | 4 | 341.830–343.807 arcsec | 197.809–200.335° |
| All pairs | 6 | 341.830–346.196 arcsec | 197.809–201.403° |

This reproduces the scale and direction seen in the BAA report's imaging. The code also computes leave-one-station-out median offsets as a sensitivity check. The displayed decimals are computational precision. The physical uncertainty is uncalibrated. The check omits covariance, photocentre systematics, any unknown exposure overlap and orbit propagation. It establishes a short-arc directional offset across the station codes under the stated interpolation model. It does not yield a separation speed or demonstrate a shared parent.

## Proposed validation change

Use this pair to test whether the association model can retain a consistent **relative astrometry** result while abstaining on **common parentage**. Freeze the observation IDs and time tags before scoring. Treat every station as one block. Start with the four bracketed pairs, set aside each station block in turn, and report separation and position-angle prediction errors alongside the rate of abstention. Compare against nearest-time differencing and a sensitivity arm that admits extrapolation or flags it explicitly. Use the brighter-object motion and the time gaps to propagate a timing uncertainty budget. Include centroid shifts and source blends as control injections. Where images exist, check whether the same underlying exposures went into separate stacks before counting them as independent. This case remains a short-arc test. A physical association needs additional epochs and a dynamical comparison with covariance. [Previous association control](2026-12-10-euclid-tracklets-and-observation-controls.md) · [Active-coma control](2026-12-11-rubin-orbit-replay-and-coma-controls.md)

## Reproduction

The frozen subset below includes all December 8 GSC6055 rows from the three station codes that reported PGC001, and all six PGC001 rows. Times are seconds since 00:00 UTC on December 8, 2026. Sky coordinates are degrees. To obtain live records, call the MPC endpoint with a GET JSON body containing `trksubs` set to a list with one designation, `output_format` set to `["ADES_DF"]`, and `ades_version` set to `"2022"`. The raw response SHA-256 values were `5a6a5974a47bc50c3108ca35d93173487e09cac47b432b7b6499c2700649cf17` for GSC6055 and `8e778c19e4808f9f6d628927037ebd6c39bd316dc9398b66eb24f2baaa93cb08` for PGC001. Temporary designations can leave the live service.

```python
from math import atan2, cos, degrees, hypot, radians
from statistics import median

bright = [
    ("204", 18827.0, 227.24775, -0.57159),
    ("204", 19752.0, 227.25506, -0.56782),
    ("W05", 39300.0, 227.40600, -0.48348),
    ("W05", 39862.0, 227.41062, -0.48115),
    ("W05", 40494.0, 227.41557, -0.47845),
    ("Z10", 20501.0, 227.26074, -0.56413),
    ("Z10", 21492.0, 227.26840, -0.56007),
]
faint = [
    ("204", 19063.7, 227.22050, -0.66127),
    ("204", 19976.4, 227.22520, -0.65772),
    ("W05", 39456.0, 227.37589, -0.57288),
    ("W05", 40370.0, 227.38141, -0.56853),
    ("Z10", 20700.0, 227.233162, -0.653694),
    ("Z10", 21690.0, 227.235021, -0.648320),
]

results = []
for station, time, ra, dec in faint:
    same_station = [row for row in bright if row[0] == station]
    nearest = sorted(same_station, key=lambda row: abs(row[1] - time))[:2]
    (_, t1, ra1, dec1), (_, t2, ra2, dec2) = sorted(nearest)
    fraction = (time - t1) / (t2 - t1)
    east = (ra - (ra1 + fraction * (ra2 - ra1))) * cos(radians(dec)) * 3600
    north = (dec - (dec1 + fraction * (dec2 - dec1))) * 3600
    separation = hypot(east, north)
    angle = degrees(atan2(east, north)) % 360
    bracketed = 0 <= fraction <= 1
    result = (station, bracketed, separation, angle)
    results.append(result)
    print(station, bracketed, f"{separation:.3f} arcsec", f"{angle:.3f} deg")

assert sum(row[1] for row in results) == 4
for station in sorted({row[0] for row in results}):
    held_out = [row for row in results if row[0] != station]
    print("omitting", station, median(row[2] for row in held_out),
          median(row[3] for row in held_out))
```

## Review disposition

The [December 12 workflow report](https://github.com/gando-code/rspheres/blob/e4628874c423df82fe5cbb95d9d2d4cf15b2e7ae/reports/latest.json) and [December 11 editorial note](2026-12-11-rubin-orbit-replay-and-coma-controls.md) were reviewed first. Crossref completed the first three queries, with the known C/2025 K1 candidate in the second, then returned a rate limit. Direct primary-source searches covered the remaining topics. No further material change was verified for capabilities 01 or 03–10, or for an applicable funding route. All six tests passed. The offline run with `python3 -m rspheres --date 2026-12-12 --vary-stress-by-date --output outputs/editorial-2026-12-12.json` reproduced the ten threat benchmarks, ten recovery cases, reference cases, stress seed and four-arm comparison exactly. The arc checks above were executed. The association-model replay remains proposed.
