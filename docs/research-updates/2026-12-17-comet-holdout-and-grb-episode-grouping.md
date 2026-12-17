# December 17, 2026 · Comet holdout and gamma-ray burst episode grouping

Affected capabilities **02** (fragment association) and **04** (paired radiation exposure and crop recovery).

## 02 · Add a later observation from a new station

The MPC provisional archive returned **15 distinct PGC001 observations across six station codes**. The added record is **Z84**, `LxlDZt4W0000CQJ2010000001`, at **2026-12-16 06:02:51.800 UTC**. The record reports a 540 s exposure, Gaia EDR3 astrometry, and nominal coordinate uncertainties of 1.5 arcsec in each component. It extends the archive span from **3.038 to 8.040 days**. The confirmed C/2026 X2 archive still contained 100 records and had no December 16 observation. I used the topocentric JPL Horizons solution **1** for the confirmed Liao-Gao comet at all 15 PGC001 epochs to measure offsets on a common basis. [MPC provisional ADES archive](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/get-obs-neocp/) · [MPC confirmed ADES archive](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/get-obs/) · [JPL Horizons API](https://ssd-api.jpl.nasa.gov/doc/horizons.html) · [December 15 archive check](2026-12-15-comet-designation-roman-catalog-and-dust-colors.md)

The Z84 record is **437.94 arcsec** from the predicted C/2026 X2 position at **211.20°** east of north. I fitted constant and linear east/north offsets to the December 8, 10 and 11 observations, with equal row weights. At the held-out December 16 epoch, the constant offset missed by **109.64 arcsec** and the linear offset missed by **13.96 arcsec**. The linear miss ranged from **9.03 to 16.59 arcsec** when an earlier station was omitted. These are positional prediction errors for one later record. The calculation uses a retrospective ephemeris for the brighter comet and does not propagate orbital covariance, photocentre shifts, or frame-level timing uncertainty. An angular trend that predicts this point more closely does not establish common parentage.

**Proposed gate.** Keep December 16 as a station-and-epoch holdout fixture. Benchmark a constant offset, linear drift and a vacuum two-orbit fit on identical frozen records. For a historical forecast, rebuild both ephemerides from records available by the cutoff. Report error and calibrated predictive coverage on multiple later station-night blocks once those exist. Match against unrelated active-coma objects and carry an abstention outcome for fragment labels. The single new point extends the extrapolation test and leaves the false-association rate unmeasured.

## 04 · Group prompt peaks before selecting paired-exposure inputs

Li and Gao identified **129 short-burst-like spectral episodes in 36 parent long bursts**. Their Figure 1 supplies a named control, **GRB 250716A**. The Fermi GBM team reports one trigger, **250716062**, with two pulses and a **T90 of about 66 s** in 50–300 keV. Konus-Wind reports a multipeaked event spanning about **235 s**, including emission before its trigger. The HEASARC catalog row gives `T90 = 66.049 ± 0.724 s` starting `4.352 s` after the Fermi trigger. I queried `fermigbrst` with `SELECT trigger_name, t90, t90_error, t90_start, duration_energy_low, duration_energy_high FROM fermigbrst WHERE trigger_name='bn250716062'`. The times refer to different quantities and windows. The spectra also use different integration windows and passbands. I verified those definitions and the parent-event identity from the two mission teams and read the new paper's episode-selection method. I did not refit the photon data. [Li and Gao, §§ II–III and Fig. 1](https://arxiv.org/html/2612.26102v1) · [Fermi GBM Circular 41102](https://gcn.nasa.gov/circulars/41102) · [Konus-Wind Circular 41109](https://gcn.nasa.gov/circulars/41109) · [HEASARC T90 definition](https://heasarc.gsfc.nasa.gov/W3Browse/all/fermigbrst.html) · [HEASARC TAP access](https://heasarc.gsfc.nasa.gov/docs/archive/apis.html)

I reran the existing two-dose exponential expression with two synthetic doses of `0.6` and used **235 s** as the separation stress input. With an illustrative one-day memory time, this gives `Δt/τ = 0.002720` and a proxy value of **1.19837**. Simultaneous doses give **1.20000**, while the repository's `Δt/τ = 0.25` reference gives **1.06728**. The Konus-Wind span supplies a scale for the scenario, with no measured peak-to-peak separation or atmospheric time constant inferred. Ejzak et al. found a weak dependence of eventual ozone depletion on duration over their equal-fluence cases and a stronger dependence on the incident spectrum. Their simulations include early chemistry and multi-year recovery. [Ejzak et al., §§3.3–3.5](https://doi.org/10.1086/509106) · [RSpheres proxy](../../rspheres/models.py)

**Proposed gate.** Use `bn250716062` as a fixture with one parent event and multiple spectral intervals. Preserve observer-frame interval times, energy bands, fits and uncertainties. Reconcile cross-instrument triggers by source, time and provenance before creating irradiation events, and prevent overlapping spectral windows from contributing fluence twice. In the atmospheric benchmark, compare a time-resolved input with an event-integrated spectrum at the same energy-resolved fluence. Use a recovery timescale only when it is supported by the response model under test. Require a separate time-resolved irradiation history for the paired-pulse arm. Keep the normalized spacing sweep and crop viability threshold as design cases. This check supplies no measured terrestrial ozone change or crop outcome.

## Reproduction

For the astrometric check, retrieve the MPC `ADES_DF` response with a GET JSON body containing `trksubs: ["PGC001"]`, `output_format: ["ADES_DF"]`, and `ades_version: "2022"`. Save it as `pgc001.json`. The retrieved response SHA-256 was `2b053e225cdb615bddb3a2b92f0d1ff01f68c104147c0d054fbd0d6f180754d0`. Archive endpoints and solution numbers can change. Run the code below as `relative.py` in that directory. It saves the topocentric ephemerides, logs their hashes and checks the JPL orbit and returned epochs.

```python
from concurrent.futures import ThreadPoolExecutor
import csv
from collections import defaultdict
from datetime import datetime
from hashlib import sha256
import json
from math import atan2, cos, degrees, hypot, radians
from pathlib import Path
from statistics import mean
from urllib.parse import urlencode
from urllib.request import urlopen

root = Path(__file__).parent
raw = (root / 'pgc001.json').read_bytes()
print('MPC snapshot', sha256(raw).hexdigest())
rows = sorted(json.loads(raw)[0]['ADES_DF'], key=lambda row: row['obstime'])
assert len({row['obsid'] for row in rows}) == len(rows)
by_station = defaultdict(list)
for row in rows:
    by_station[row['stn']].append(row)

def relative(group):
    station = group[0]['stn']
    epochs = [datetime.fromisoformat(row['obstime'].replace('Z', '+00:00')) for row in group]
    params = {
        'format': 'json', 'COMMAND': "'DES=C/2026 X2;'", 'CENTER': f"'{station}@399'",
        'EPHEM_TYPE': "'OBSERVER'", 'TLIST_TYPE': "'CAL'", 'TIME_TYPE': "'UT'",
        'TLIST': ' '.join(f"'{time:%Y-%m-%d %H:%M:%S.%f}'" for time in epochs),
        'TIME_DIGITS': "'FRACSEC'", 'ANG_FORMAT': "'DEG'", 'QUANTITIES': "'1'",
        'EXTRA_PREC': "'YES'", 'CSV_FORMAT': "'YES'",
    }
    path = root / f'x2-{station}.json'
    if not path.exists():
        with urlopen('https://ssd.jpl.nasa.gov/api/horizons.api?' + urlencode(params), timeout=20) as response:
            path.write_bytes(response.read())
    result = json.loads(path.read_bytes())['result']
    source = next(line for line in result.splitlines() if line.startswith('Target body name:'))
    assert "{source: JPL#1}" in source, source
    print(station, source, sha256(path.read_bytes()).hexdigest())
    body = result.split('$$SOE')[1].split('$$EOE')[0].strip()
    predicted = list(csv.reader(body.splitlines(), skipinitialspace=True))
    assert len(predicted) == len(group)
    output = []
    for row, time, coord in zip(group, epochs, predicted):
        returned = datetime.strptime(coord[0], '%Y-%b-%d %H:%M:%S.%f')
        assert abs((time.replace(tzinfo=None) - returned).total_seconds()) < .002
        ra, dec = map(float, coord[3:5])
        east = 3600 * ((float(row['ra']) - ra + 180) % 360 - 180) * cos(radians(dec))
        north = 3600 * (float(row['dec']) - dec)
        output.append((time, station, east, north))
    return output

with ThreadPoolExecutor(max_workers=3) as executor:
    samples = sorted(point for subset in executor.map(relative, by_station.values()) for point in subset)
for time, station, east, north in samples:
    print(time.isoformat(), station, 'offset', *(round(value, 3) for value in
          (east, north, hypot(east, north), degrees(atan2(east, north)) % 360)))
print('span days', (samples[-1][0] - samples[0][0]).total_seconds() / 86400)
training = [row for row in samples if row[0].day < 16]
latest = samples[-1]

def constant_model(sample):
    return mean(row[2] for row in sample), mean(row[3] for row in sample)

def linear_model(sample):
    times = [(row[0] - latest[0]).total_seconds() / 86400 for row in sample]
    t_mean = mean(times)
    variance_sum = sum((x - t_mean) ** 2 for x in times)
    expected = []
    for column in (2, 3):
        average = mean(row[column] for row in sample)
        slope = sum((x - t_mean) * (row[column] - average)
                    for x, row in zip(times, sample)) / variance_sum
        expected.append(average - slope * t_mean)
    return expected

for model in (constant_model, linear_model):
    prediction = model(training)
    print(model.__name__, *map(lambda value: round(value, 3), prediction),
          'holdout error', round(hypot(latest[2] - prediction[0], latest[3] - prediction[1]), 3))
for station in sorted({row[1] for row in training}):
    subset = [row for row in training if row[1] != station]
    prediction = linear_model(subset)
    print('omit', station, round(hypot(latest[2] - prediction[0], latest[3] - prediction[1]), 3))

# Capability 04 surrogate replay. The memory times are illustrative.
from math import exp

for seconds, memory in ((0, 86400), (235, 86400), (235, 365.25 * 86400)):
    gap = seconds / memory
    print('GRB normalized separation and proxy', gap, 0.6 * (1 + exp(-gap)))
print('repository quarter-memory reference', 0.6 * (1 + exp(-0.25)))
```

## Review disposition

I read the [latest available daily report](https://github.com/gando-code/rspheres/blob/2d925ae196022944b8c636aff785d6c16cc7fba8/reports/latest.json), dated December 16, and the [December 16 editorial note](2026-12-16-fast-asteroid-astrometry.md) first. The [latest visible scheduled run](https://github.com/gando-code/rspheres/actions/runs/49928356955) succeeded, while the report logged an HTTP 429 beginning with capability 03 and omitted Crossref queries for 04–10. The report's C/2025 K1 DOI was previously reviewed. I checked the missed topics independently using journal, arXiv and mission sources. [Hera imaging](https://www.esa.int/articles/about-us/directorates/operations/space-safety/hera/hera-closes-in-on-worldlet-in-motion) gives closer resolved morphology in the Didymos system. The new [Euclid](https://arxiv.org/abs/2612.25485) and [Gaia](https://arxiv.org/abs/2612.25759) stellar searches characterize selection and contamination in distant high-velocity samples. [Dust dynamics](https://arxiv.org/abs/2612.26416) and [strong gravitational lensing](https://arxiv.org/abs/2612.25924) use regimes outside the repository's local screens. These and the additional archive and literature checks yielded no verified change to the other eight capabilities. The [NASA ROSES listing](https://science.nasa.gov/roses/) and [Roman Cycle 2 call](https://science.nasa.gov/astrophysics/programs/physics-of-the-cosmos/community/roman-space-telescope-cycle-2-call-for-proposals-open/) yielded no new applicable deadline.

All six repository tests passed. The December 16 offline rerun matched the checked-in follow-up benchmark, threat benchmarks, recovery stress results, reference cases and stress seed exactly. An offline December 17 run also completed. The new astrometric calculations and the exponential sensitivity check were executed. The cutoff-limited orbit fit, atmospheric chemistry benchmark and crop experiment remain proposed.
