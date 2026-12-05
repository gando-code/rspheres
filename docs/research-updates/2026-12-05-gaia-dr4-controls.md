# December 5, 2026 · Gaia DR4 adds stellar-encounter and microlensing controls

Affected capabilities **03 (paired stellar encounters)** and **08 (extended-mass detection)**. ESA released Gaia DR4 on December 2 with 66 months of observations and epoch astrometry and photometry. The two controls below add named archive records to the validation plan. [ESA release](https://www.esa.int/articles/about-us/directorates/science/gaia/gaia-unveils-two-billion-star-map-of-our-galaxy-and-beyond) · [ESA/DPAC data documentation](https://gea.esac.esa.int/archive/documentation/GDR4/)

## 03 · Separate input precision from encounter-model uncertainty

The ESA TAP service returned DR3 and DR4 records for GJ 710, identified by source ID `4270814637616488064` and matching sky position. DR4's formal proper-motion and radial-velocity errors are smaller, and the central velocities changed. For the same uncorrected straight-line calculation, DR3 gives **0.051255 pc in 1.29413 Myr** and DR4 gives **0.052288 pc in 1.27940 Myr**, measured from each row's reference epoch. These are deterministic input checks. They have no uncertainty interval and omit the Galactic potential, barycentric radial-velocity corrections, astrometric covariance, and selection effects. A published integrated calculation using corrected velocities gives about **0.0621 pc in 1.345 Myr**. The gap between these calculation conventions exceeds the small DR3-to-DR4 shift under the shared straight-line model. [SIMBAD cross-identification](https://simbad.cds.unistra.fr/simbad/sim-id?Ident=Gl+710) · [Torres et al., Table 3 and §4.1](https://arxiv.org/abs/2605.16496)

| Field | DR3 | DR4 |
|---|---:|---:|
| Reference epoch | 2016.0 | 2017.5 |
| Parallax, mas | 52.3962922 | 52.3900855 |
| Proper motion in RA, mas/yr | −0.4140637 ± 0.0194330 | −0.4308055 ± 0.0055428 |
| Proper motion in Dec, mas/yr | −0.1084751 ± 0.0165650 | −0.0972113 ± 0.0048871 |
| Catalog radial velocity, km/s | −14.419985 ± 0.256310 | −14.587705 ± 0.138917 |

**Next benchmark change.** Retain the existing encounter range for stress tests. Use GJ 710 as a release-to-release control for astrometry, radial velocity, units and propagation. Then put both releases at a common epoch and compare encounter ensembles with the full astrometric covariance, independently sourced radial-velocity corrections and the same Galactic potential. Separate catalog revision, correction choice and dynamics by varying one at a time. Run the paired-stellar-kick control on identical initial comet samples and score whether any gain survives these input variants. The single genuine flyby control supplies no evidence about the probability or severity of paired comet showers.

## 08 · Add an observed compact-lens control before classifying profiles

The Gaia catalogue paper and a December 3 follow-up preprint analyze **GaiaDR4-ULENS-0826**. The follow-up reports an inferred isolated black hole mass of **5.44 solar masses** with a 16th–84th posterior percentile range of **4.74–6.26**, based on a joint photometric and astrometric fit. Both analyses use Gaia observations. Their agreement is not independent acquisition. [Gaia microlensing catalogue](https://arxiv.org/abs/2612.04044) · [Kaczmarek et al., §4.2 and Table 3](https://arxiv.org/abs/2612.06217)

I retrieved the ESA archive row for the **source star** `4511290951726598656`, solution `375733909536726933`. It contains a Level 2 fit timescale of **104.255356 days**, parallax components **0.014013873** and **−0.09432601**, and a Level 3 Einstein angle of **4.7112346 mas**. The rounded components give parallax magnitude **0.0953613**. Dividing the angle by 8.144 times that magnitude gives a point-lens central-value check of **6.066 solar masses**. This is arithmetic on sequential catalog fit fields, with no epoch refit or uncertainty propagation. It differs from both papers' published joint-fit mass summaries. ESA flags known issues affecting fields in the table. [ESA field definitions](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_variability/ssec_dm_vari_microlensing.html)

**Next benchmark change.** Use 0826 as a positive control for a compact-lens detection and for astrometric plus photometric inference. Preserve Gaia's along-scan measurement directions and uncertainties. Freeze event selection before evaluation, and keep a crowding/blending case such as Balorysia as a contamination and abstention test. Compare photometry-only and joint fits on held-out epochs. Score lens detection independently of profile identification, report flags and time-series residuals, and use matched extended-lens injections to test identifiability. This observed example is at an inferred kiloparsec distance and tests lensing discrimination, with no calibration of the local Solar System transit rate, dynamical ranging sensitivity, or extended-core detection. Retain the exterior-profile degeneracy from the December 4 note.

## Reproduction and scope

The following read-only queries reproduce the catalog extraction and arithmetic. Raw response SHA-256 values for this review were `1eaf6162847933aa14ec67102a42a31fc7186fa2a9a8725584abc89e18541ed6` (DR3 GJ 710), `537ce56c1d577de590a0446088bba15716780a5996b03c3e79f61f3102432331` (DR4 GJ 710), and `6a2f7ebb58325eb2b1b7c3d98b330ac8b58a79d6a09fb254ca4300302b356d4b` (DR4 lens). Changing serialization may change the raw digest. Keep data solution IDs and hashes in the pilot manifest.

```python
from csv import DictReader
from math import hypot, pi
from urllib.parse import urlencode
from urllib.request import urlopen

service = "https://gea.esac.esa.int/tap-server/tap/sync"


def pull(query):
    request = urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=query))
    with urlopen(f"{service}?{request}", timeout=30) as response:
        raw = response.read(100_001)
    if len(raw) > 100_000:
        raise ValueError("unexpected ESA TAP response size")
    rows = list(DictReader(raw.decode().splitlines()))
    if len(rows) != 1:
        raise ValueError("expected one ESA TAP result")
    return rows[0]


pc_km = 149597870.7 * 648000 / pi
for release in ("gaiadr3", "gaiadr4"):
    row = pull(f"""
        SELECT TOP 2 source_id, ref_epoch, ra, dec, parallax, pmra, pmdec,
        radial_velocity, parallax_error, pmra_error, pmdec_error, radial_velocity_error
        FROM {release}.gaia_source WHERE source_id=4270814637616488064
    """)
    distance = 1000 / float(row["parallax"])
    tangential = 4.74047 * (distance / 1000) * hypot(float(row["pmra"]), float(row["pmdec"]))
    radial = float(row["radial_velocity"])
    speed = hypot(radial, tangential)
    print(release, distance * tangential / speed,
          -distance * pc_km * radial / (speed**2 * 365.25 * 86400 * 1e6))

row = pull("""
    SELECT TOP 2 source_id, solution_id, paczynski2_te, paczynski2_parallax_north,
    paczynski2_parallax_east, paczynski3_einstein_radius
    FROM gaiadr4.vari_microlensing WHERE source_id=4511290951726598656
""")
parallax = hypot(float(row["paczynski2_parallax_north"]), float(row["paczynski2_parallax_east"]))
print(row["solution_id"], parallax, float(row["paczynski3_einstein_radius"]) / (8.144 * parallax))
```

The six local tests passed. The December 5 offline run completed ten threat screens and ten recovery stress cases, and its fixed-seed four-arm replay matched the committed December 4 report. Parameters and numerical gates remain unchanged. The published December 4 GitHub report recorded a metadata rate limit after the first two successful queries, so this review used primary observatory, mission, and journal/preprint sources directly. For capabilities 01, 02, 04–07, 09, and 10, this review established no additional benchmark update. The new Hera crater image is mission context and supplies no comet-family labels for 02. NASA's ROSES-27 announcement remains a program watch item. No newly open applicable solicitation was verified. [ESA Hera image](https://www.esa.int/articles/about-us/directorates/operations/space-safety/hera/didymos-and-dimorphos-2) · [NASA ROSES-27 notice](https://science.nasa.gov/astrophysics/programs/physics-of-the-cosmos/community/current-roses-remains-open-next-roses-in-late-2026/)
