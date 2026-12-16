# December 16, 2026 · Fast asteroid astrometry and timestamp error

Affected capability **01** (independent-view follow-up). The existing synthetic comparison uses abstract observation scores. The proposed astrometric replay needs to account for shared timestamp errors before it can test whether a second viewpoint improves orbit constraints. [Capability catalog](../02-capabilities.md) · [Validation plan](../04-validation.md)

## Evidence and executed check

Maigurova et al. report that during the 2025 FA22 campaign, fast optical tracklets had inferred offsets from **−2.6 to +0.5 s**, with a **0.35 s** median magnitude. The paper identifies an along-track orbit error as a confounder and uses residuals against the final JPL solution, whose fitted observation subset and weights are unpublished. The 2025 flyby was an IAWN characterization exercise. The earlier 2019 XS campaign supplies a separate timing reference. [FA22 preprint, §3](https://arxiv.org/html/2612.23675v1#S3) · [IAWN FA22 campaign](https://iawn.net/obscamp/2025FA22/) · [2019 XS timing campaign paper](https://doi.org/10.3847/PSJ/ac7224)

I retrieved the MPC ADES 2022 archive response, which contained **3,319 unique optical records from 133 observatories**. The paper reports 3,326 observations. I could not reconcile that seven-row difference. For a three-station slice I retrieved topocentric JPL Horizons solution **69** at each reported timestamp. I projected observed-minus-computed positions onto and across the apparent motion direction and calculated the mean of the per-record timing equivalents, `−along_track / angular_rate`. The paper reports **−0.11 ± 0.04 s** for 089 and **0.00 ± 0.02 s** for X08. The two high-rate checks below are consistent with those values despite differences in row count and filtering. The run kept all Gaia-reduced observations in the chosen window, including any rows the authors excluded. [MPC observations API](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/get-obs/) · [JPL Horizons API](https://ssd-api.jpl.nasa.gov/doc/horizons.html)

| MPC station | Tracklet start (UTC, 2025) | Records | Mean speed (arcsec/min) | Mean timing equivalent (s) | Along / cross-track RMS (arcsec) |
|---|---|---:|---:|---:|---:|
| 089 | Sep 18 22:50 | 37 | 103.896 | −0.104 | 0.395 / 0.381 |
| X08 | Sep 19 07:58 | 17 | 71.204 | −0.008 | 0.082 / 0.145 |
| 069 | Sep 19 21:37 | 89 | 39.301 | −1.584 | 1.072 / 0.155 |

At the measured 089 rate, a hypothetical **0.35 s** shared offset displaces a position by **0.606 arcsec** along track. A **2.6 s** offset at that same rate gives **4.502 arcsec**. These are sensitivity calculations using the published magnitude and observed rate. The 069 tracklet falls below the paper's high-rate threshold and illustrates why a large timing equivalent alone cannot certify a clock error. This check uses a fitted reference orbit and cannot establish a clock correction, predict held-out orbit errors, or measure the performance of a separate infrared viewpoint.

## Proposed validation change

1. Add a station-night timestamp offset to the realistic optical orbit fit. For a centered offset uncertainty `σ_t` in seconds and a vector `v` of projected angular velocities in arcsec/s for one tracklet, add `σ_t² vvᵀ` to its centroid covariance. Keep the rate and timing sign conventions explicit, and keep all records from one station-night together in each split. Check the published `−2.6`, `−0.35`, `0`, and `+0.5 s` shifts as stress cases. The `−0.35 s` case uses the published median magnitude and predominant sign as a test input.
2. Treat 2025 FA22 as a retrospective regression check. Fit cutoff-limited reference orbits on calibration observations and evaluate on whole held-out station-nights. Use the 2019 XS timing data as an external calibration comparison and freeze selections before scoring an unseen object. Compare independent centroid errors with the shared offset model at the same observing budget. Report along- and cross-track residuals, coverage of nominal 95% prediction intervals, and abstentions by angular rate. Use independently calibrated exposure timing where available. Estimate uncertainty in coverage by resampling whole station-nights. If the orbit and clock terms remain unresolved, propagate their joint uncertainty into the result.
3. Apply the existing **25% relative miss reduction** gate at equal workload with no added false alerts and a paired 95% interval excluding zero gain. The FA22 calculation tests an input error model. It does not populate the actionable-impact holdout or change the synthetic detectability scores.

## Reproduce the executed check

Save the following as `fa22_replay.py` in an empty directory and run `python3 fa22_replay.py`. It downloads the documented public inputs and caches responses for repeat analysis. The MPC snapshot SHA-256 is `6ebd4de43c052f833ac9592d8ca7bd3cbb698e17506a9ff812f4841e37d971ac`. Archive payloads can change. Preserve the response files and record any new digest or JPL solution number when comparing results. The script intentionally stops if the JPL orbit changes.

```python
import csv
from datetime import datetime, timedelta
from hashlib import sha256
import json
from math import cos, hypot, radians, sqrt
from pathlib import Path
from statistics import mean, median, stdev
from urllib.parse import urlencode
from urllib.request import Request, urlopen

root = Path(__file__).resolve().parent
archive_path = root / 'fa22-ades.json'
if not archive_path.exists():
    request = Request(
        'https://data.minorplanetcenter.net/api/get-obs',
        data=json.dumps({'desigs': ['2025 FA22'], 'output_format': ['ADES_DF'],
                         'ades_version': '2022'}).encode(),
        method='GET', headers={'Content-Type': 'application/json'},
    )
    with urlopen(request, timeout=30) as response:
        archive_path.write_bytes(response.read())
raw = archive_path.read_bytes()
rows = json.loads(raw)[0]['ADES_DF']
print('MPC', len(rows), len({row['obsid'] for row in rows}),
      len({row['stn'] for row in rows}), sha256(raw).hexdigest())

def rms(values):
    return sqrt(mean(value ** 2 for value in values))


# Fixed three-station retrospective slice. UTC grouping is by 0.4-day gap.
for station in ('089', 'X08', '069'):
    observations = sorted((row for row in rows
                           if row['stn'] == station
                           and '2025-09-18' <= row['obstime'][:10] <= '2025-09-20'
                           and (row['astcat'] or '').startswith('Gaia')),
                          key=lambda row: row['obstime'])
    times = [datetime.fromisoformat(row['obstime'].replace('Z', '+00:00'))
             for row in observations]
    groups = []
    last = None
    for start in range(0, len(times), 10):
        batch = times[start:start + 10]
        params = {
            'format': 'json', 'COMMAND': "'DES=2025 FA22;'", 'CENTER': f"'{station}@399'",
            'EPHEM_TYPE': "'OBSERVER'", 'TLIST_TYPE': "'CAL'", 'TIME_TYPE': "'UT'",
            'TLIST': ' '.join(f"'{time:%Y-%m-%d %H:%M:%S.%f}'" for time in batch),
            'TIME_DIGITS': "'FRACSEC'", 'ANG_FORMAT': "'DEG'", 'QUANTITIES': "'1,3'",
            'EXTRA_PREC': "'YES'", 'CSV_FORMAT': "'YES'",
        }
        path = root / f'horizons-{station}-{start}.json'
        if not path.exists():
            with urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?' + urlencode(params), timeout=20) as response:
                path.write_bytes(response.read())
        result = json.loads(path.read_bytes())['result']
        assert '{source: JPL#69}' in result, result[:1200]
        body = result.split('$$SOE')[1].split('$$EOE')[0].strip()
        ephemerides = list(csv.reader(body.splitlines(), skipinitialspace=True))
        assert len(ephemerides) == len(batch)
        for row, time, ephemeris in zip(observations[start:start + 10], batch, ephemerides):
            returned = datetime.strptime(ephemeris[0], '%Y-%b-%d %H:%M:%S.%f')
            assert abs((time.replace(tzinfo=None) - returned).total_seconds()) < .002
            ra, dec, east_rate, north_rate = map(float, ephemeris[3:7])
            east = 3600 * ((float(row['ra']) - ra + 180) % 360 - 180) * cos(radians(dec))
            north = 3600 * (float(row['dec']) - dec)
            rate = hypot(east_rate, north_rate)
            along = (east * east_rate + north * north_rate) / rate
            across = (-east * north_rate + north * east_rate) / rate
            if last is None or time - last > timedelta(days=.4):
                groups.append([])
            groups[-1].append((time, rate / 60, along, across))
            last = time
    for group in groups:
        along = [point[2] for point in group]
        across = [point[3] for point in group]
        rate = mean(point[1] for point in group)
        offset = mean(-60 * point[2] / point[1] for point in group)
        if len(group) < 2:
            continue
        passes = (len(group) >= 8 and rate >= 60
                  and abs(mean(along) - median(along)) < 0.3 * stdev(along))
        print(station, group[0][0].isoformat(), group[-1][0].isoformat(), len(group),
              f'rate={rate:.3f} offset={offset:+.4f} AT={rms(along):.4f} CT={rms(across):.4f}',
              'eligible=', passes)

for offset in (0.35, 2.6):
    print(f'Along-track displacement at 103.896 arcsec/min with {offset}s offset:',
          f'{offset * 103.896 / 60:.3f} arcsec')
```

## Review disposition

I read the [December 16 daily report](https://github.com/gando-code/rspheres/blob/66fd67cae5006ff15f32262327990c2e46e16742/reports/latest.json) and the [December 15 editorial note](2026-12-15-comet-designation-roman-catalog-and-dust-colors.md) first. The [scheduled Actions run](https://github.com/gando-code/rspheres/actions/runs/49746390776) completed successfully. The ten bibliographic queries completed and the DOI leads repeated. I found no new applicable deadline in the [NASA ROSES updates](https://science.nasa.gov/roses/) or the [Roman Cycle 2 call](https://science.nasa.gov/astrophysics/programs/cosmic-origins/community/roman-space-telescope-cycle-2-call-for-proposals/).

The other leads supplied no verified change to a project gate. The new [TESS exocomet report](https://arxiv.org/html/2612.25147v1) describes distant line-of-sight transits. The [white dwarf binary simulation](https://arxiv.org/abs/2612.24189) studies ejection in a black-hole encounter, a different geometry from the stellar collision in 07. The [joint pulsar binary fit](https://arxiv.org/abs/2612.24397) measures a known binary's masses and supplies no new local extended-mass limit for 08. The [wormhole calculation](https://arxiv.org/abs/2612.23674) examines stability in a different gravity model from 10's spherical compactness screen.

The six offline tests passed. The December 16 CLI rerun matched the checked-in follow-up benchmark, ten threat benchmarks, ten recovery stress cases, reference cases, and stress seed exactly. The FA22 retrospective residual check was executed. The timestamp-aware orbit fit and blinded end-to-end replay remain proposed.
