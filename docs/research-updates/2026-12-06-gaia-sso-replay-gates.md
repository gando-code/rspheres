# December 6, 2026 · Gaia moving-object replay gates

Affected capabilities **01 (sunward observation replay)** and **02 (fragment association)**. Gaia DR4 gives the pilot a route to archived space-based optical astrometry. ESA's December 2 release notes and the collaboration's moving-object paper identify concrete ingestion and orbit-fit failure modes. These are validation changes for the planned observation replay.

## 01 · Check catalog identity and phase-angle units before scoring

An ESA TAP query on December 6 returned two source metadata rows for **(433) Eros**, both with Gaia source ID `-4284962966` and `type=3`. Their `n_observations` fields are **329** and **2**. ESA's December 2 erratum explicitly identifies the 329-observation entry as the correct metadata row. This reproduced the erratum directly. The query also returned asteroid **(391) Ingeborg**, illustrating why the number in comet **391P/Kowalski** cannot be substituted for an asteroid number. Identify each object with the appropriate category and designation before joining. [ESA known issues](https://www.cosmos.esa.int/web/gaia/dr4-known-issues) · [ESA source table definitions](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_solar_system/ssec_dm_sso_source.html)

Joining observations to both Eros metadata rows by source ID would duplicate each matched measurement. In a local fixture built from these two fetched keys and three illustrative CCD observations across two transits, the naive join returned **six rows for three distinct observations**. This is a fixture result. The current epoch-astrometry endpoint attempts timed out, and the mirror returned a gateway error. The row counts above therefore verify the source metadata and the mechanical join failure, with no claim of downloading the full CCD series.

ESA also reports that the Gaia DR4 `sso_observation.phase_angle` values are in **radians** despite the archive field documentation listing degrees. Normalize explicitly at ingestion, preserving the raw value and the release-specific override. For a synthetic 0.8-radian value, the expected output is **45.8366 degrees**. This is the Sun–object–observer phase angle. To quantify sunward coverage, compute solar elongation separately from dated observer and object positions and use the documented coverage denominator. [ESA known issues](https://www.cosmos.esa.int/web/gaia/dr4-known-issues) · [ESA epoch observation fields](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_solar_system/ssec_dm_sso_observation.html)

**Proposed ingestion acceptance gate.** For Eros, apply ESA's documented row resolution and assert that metadata attachment preserves the set and count of observation IDs in the selected series. Reject or quarantine other unexpected multiple metadata matches until a release-specific rule is documented. Assert distinct roles for Gaia transit IDs, CCD observation IDs, physical object IDs, and independent observing lineages. A duplicate join or a phase-unit mismatch invalidates a replay before scoring. Continue using Rubin/MPC and 3I/ATLAS for the existing controls. Gaia's archival optical data improve validation of timing and geometry handling. They provide no measurement of a future infrared system's discovery performance.

## 02 · Hold out transits and represent comet-activity alternatives

Gaia DPAC models random CCD errors and a shared systematic component within each transit. CCD measurements in the same transit can improve a fit while retaining shared uncertainty. Use whole transits as the minimum split unit and keep entire observing blocks or apparitions together when testing cross-epoch or cross-apparition generalization. Reconstruct time and observer position using the archive conventions. Keep catalog orbit-fit rejection flags out of a historical replay's eligibility decisions if their values depend on later observations. Test that feature assembly uses only data available at the cutoff. [ESA astrometric error model](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu4sso/sec_cu4sso_processingsteps/ssec_cu4sso_astrometryerrormodel.html) · [ESA astrometric processing](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu4sso/sec_cu4sso_processingsteps/ssec_cu4sso_astrometryprocessing.html)

The Gaia team's December 2 paper gives a specific activity-sensitive comparison for periodic comet **391P/Kowalski**. For nine accepted Gaia observations in a single apparition, adding Gaia astrometry to the longer observational record changed the fitted radial non-gravitational parameter's sign and increased its formal significance, while residual sensitivity and the influence of the high-weight observations still need checking. Table 7 reports median random errors of about **6 mas along scan** and **1,224.9 mas across scan** for the Gaia sample discussed. The result supports including a one-nucleus, activity-affected model in the comparison. It neither labels a split for the comet nor isolates a unique mechanism for the fitted residuals. Reported acceleration parameters were reviewed in the primary paper without refitting them. [Tanga et al., §7.2 and Tables 6–7](https://arxiv.org/html/2612.04628v1#S7.SS2)

**Proposed association acceptance gate.** Compare gravitational, single-nucleus activity and common-parent fragment models. Keep the previously identified K1 resolved sequence as the positive split control. Use 391P as an activity-sensitive comparison and withhold a whole observing block before claiming that a split model performs better on held-out measurements. Allow an indeterminate outcome and report the false split rate in injections with known one-body labels. Model anisotropic errors and shared transit terms when evaluating the held-out score. Use Gaia's published flags as offline diagnostics and evaluate any filter with an availability audit. The existing four-arm performance threshold remains as defined.

## Reproduction

This reproduces the metadata query and local fixture calculation. The December 6 TAP CSV SHA-256 was `50be10db333b50cfcbfd06fef0408ce79aa93ee2ff30fa52021dd8a55677f40f`; server-side ordering or serialization can change the digest independently of the result.

```python
import csv
from hashlib import sha256
from math import degrees, sqrt
from urllib.parse import urlencode
from urllib.request import urlopen

query = """SELECT TOP 16 source_id,number_mp,denomination,type,n_observations
FROM gaiadr4.sso_source
WHERE number_mp=391 OR number_mp=433 OR denomination LIKE '%Kowalski%'"""
params = urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=query))
with urlopen("https://gea.esac.esa.int/tap-server/tap/sync?" + params, timeout=40) as response:
    body = response.read(100_001)
if len(body) > 100_000:
    raise ValueError("unexpected TAP response size")
print(sha256(body).hexdigest())
rows = list(csv.DictReader(body.decode().splitlines()))
eros = [row for row in rows if row["number_mp"] == "433" and row["type"] == "3"]
assert len(eros) == 2 and len({row["source_id"] for row in eros}) == 1
assert {int(row["n_observations"]) for row in eros} == {2, 329}

fixture = [("ccd-1", "transit-a"), ("ccd-2", "transit-a"), ("ccd-3", "transit-b")]
naive = [record for _ in eros for record in fixture]
assert (len(naive), len(set(naive)), len({transit for _, transit in naive})) == (6, 3, 2)
print(degrees(0.8))
# Illustrative one-axis variance of a mean for nine CCDs with 3 mas
# independent noise and 3 mas common systematic error.
print(sqrt(3**2 / 9 + 3**2), sqrt((3**2 + 3**2) / 9))
```

The synthetic uncertainty check gives **3.162 mas** with a shared term and **1.414 mas** if the same term is incorrectly treated as independent. It illustrates the grouping requirement and is not a Gaia error estimate for Eros or Kowalski.

## Review disposition

All six local tests passed. The December 6 offline run executed ten threat screens and ten recovery stress cases, and its fixed-seed four-arm benchmark matched the December 5 GitHub report exactly. The input fixes and holdout gates above remain proposals for the observational benchmark. The synthetic model and its parameters were preserved.

The December 5 report published successfully and recorded a Crossref rate limit at capability 03. The lone retained DOI was the K1 paper reviewed on December 4. This review used primary sources and found no additional material model changes for 03–10 or a newly open, applicable NASA solicitation. ESA's Hera images add mission context without supplying independent comet-family labels. [NASA ROSES notice](https://science.nasa.gov/astrophysics/programs/cosmic-origins/community/current-roses-remains-open-next-roses-in-late-2026/)
