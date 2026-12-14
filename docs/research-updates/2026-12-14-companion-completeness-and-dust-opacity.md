# December 14, 2026 · Gaia companion completeness and dust opacity

Affected capabilities **03** (paired stellar encounters) and **05** (dust attenuation and low-light recovery).

## 03 · Test encounter selection when a companion is unresolved

The new Gaia DR4 imaging benchmark compares the main catalog against three high-resolution imaging samples. In the two SOAR samples, the four Table 1 bins below **0.15 arcsec** contain **983 imaged companions**, of which the main catalog recovers **12** as separate sources. Another **15** are indeterminate. I summed the published bins and reproduced **1.22%** confirmed recovery, or **2.75%** if all indeterminate matches are counted as recovered. The next bin, **0.15–0.20 arcsec**, gives **102 of 349** recovered (**29.23%**) and 12 indeterminate. These are conditional recovery fractions for the paper's imaging sample. They cannot give the probability that a particular star is binary. The authors also report that supplementary Gaia tables recover some companions missed in the main catalog, with limited recovery below 0.15 arcsec. I verified the table arithmetic and did not independently redo the crossmatch. [Imaging study, Table 1 and §§III.1–III.3](https://arxiv.org/html/2612.17811v1) · [ESA Gaia DR4 documentation](https://gea.esac.esa.int/archive/documentation/GDR4/)

**Proposed gate.** Extend the catalog replay with a companion-confusion control as well as the missing-velocity control already proposed for HD 7977. Start with the study's imaging-labeled SOAR bins, pin the imaging and Gaia epochs, and split entire host systems before matching or tuning. Compare selection using only the main catalog with selection that also checks the supplementary astrometry, multiplicity flags and available independent imaging. Inject measurable photocentre motion and fit under both single-star and unresolved binary alternatives. Report true companion recoveries, false associations, and changes to the encounter eligibility decision at the same false-match budget. Keep cases with unresolved center-of-mass motion indeterminate. This adds a measurable catalog-selection failure mode. It leaves HD 7977's physical orbit and companion status unresolved and supplies no revised paired-encounter rate. [December 13 encounter-selection review](2026-12-13-gaia-encounter-selection.md)

## 05 · Test grain-dependent extinction before interpreting screen mass

The December 11 Stardust preprint couples grain size and composition to radiation pressure, Poynting–Robertson drag and collisional removal. It supplies a one-dimensional thermal-emission benchmark fitted to the cold outer belt of **Fomalhaut**, an A-type star. The authors find that the size-distribution slope is a major source of sensitivity. Their F3V example also exhibits a size-dependent blowout window for one modeled ice mixture. This is a reason to test the grain-population assumptions, including cases where a single minimum retained radius is inadequate. I reviewed the equations, Table 1, and the Fomalhaut comparison, and confirmed that the authors link a public model and analysis repository. I did not run Stardust or refit the photometry. Fomalhaut's observed infrared emission and the modeled radial geometric optical depth do not supply the attenuation in the repository's Sun-like, 1 AU projected screen. [Stardust preprint, §§2, 3.6–3.7 and 7](https://arxiv.org/html/2612.17879v1) · [Model code](https://github.com/shanehengst/Stardust) · [Analysis repository](https://github.com/shanehengst/Stardust_paper) · [NASA Webb imaging](https://science.nasa.gov/missions/webb/webb-looks-for-fomalhauts-asteroid-belt-and-finds-much-more/)

**Executed sensitivity check.** For the same 1 AU-radius screen and 10% direct-beam attenuation, I kept the projected area and optical depth fixed and replaced the fixed mass opacity with an illustrative spherical-grain distribution. The number of grains per unit radius scales as radius to the power −q. I used density **3,300 kg/m³**, the paper's astronomical-silicate density, and assumed a constant extinction efficiency of **1**. The sizes **1 or 10 µm to 1,000 µm** and slopes below are sensitivity inputs. They are not a fitted solar grain population. The calculation ignores scattered light entering the beam and uses no Earth-atmosphere or crop response. The original fixed-opacity screen gives **7.41 × 10¹⁸ kg**. Under the test distribution, the calculated opacity and mass can differ substantially even at the same attenuation.

| Size-distribution slope q | Minimum grain radius | Effective opacity | Mass at 10% attenuation |
|---|---:|---:|---:|
| 3.0 | 1 µm | 1.57 m²/kg | 4.71 × 10²¹ kg |
| 3.0 | 10 µm | 1.06 m²/kg | 7.01 × 10²¹ kg |
| 3.5 | 1 µm | 7.19 m²/kg | 1.03 × 10²¹ kg |
| 3.5 | 10 µm | 2.27 m²/kg | 3.26 × 10²¹ kg |
| 4.0 | 1 µm | 32.87 m²/kg | 2.25 × 10²⁰ kg |
| 4.0 | 10 µm | 4.89 m²/kg | 1.52 × 10²¹ kg |

**Proposed gate.** Keep the fixed-opacity screen as the analytic control. Pin the authors' code and use the cold-belt fit as an infrared reproduction test. For the separate solar scenario, compute optical extinction efficiency across the photosynthetically active band from a declared grain composition and solar spectrum. Evolve the size distribution and compare the wavelength-dependent transmitted photon flux at the same projected geometry and delivered mass. Record opacity and required mass at each phase, with bound and unbound grains included consistently. Require specified attenuation to persist over the test window with a consistent replenishment and loss budget before using it as a physical forcing for recovery. Keep 100%, 90%, and 70% light levels as controlled growth tests. The executed calculation tests only the opacity and mass conversion. It establishes neither duration nor a likely Solar System dust event. [Capability catalog](../02-capabilities.md)

## Reproduction

The Python 3 check transcribes the relevant SOAR counts from Table 1 and evaluates the direct-beam mass conversion. Its area-per-mass ratio uses the second and third moments of the grain number distribution.

```python
from math import isclose, log, log1p, pi

# Counts from the four <0.15 arcsec rows in the two SOAR samples.
close_bins = [(34, 0, 0), (46, 0, 0), (500, 0, 9), (403, 12, 6)]
next_bins = [(41, 10, 2), (308, 92, 10)]
for bins in (close_bins, next_bins):
    total, recovered, indeterminate = map(sum, zip(*bins))
    print(total, recovered, indeterminate, 100 * recovered / total,
          100 * (recovered + indeterminate) / total)

# Illustrative optical direct-beam screen with spherical grains.
au = 149_597_870_700
density = 3300
q_ext = 1
tau = -log1p(-0.10)
area_tau = pi * au**2 * tau
print("fixed-opacity fiducial, kg:", area_tau / 1000)


def size_moment(power, low, high):
    exponent = power + 1
    if isclose(exponent, 0, abs_tol=1e-12):
        return log(high / low)
    return (high**exponent - low**exponent) / exponent


for q in (3.0, 3.5, 4.0):
    for minimum_um in (1, 10):
        low, high = minimum_um * 1e-6, 1e-3
        area_per_mass = (3 * q_ext / (4 * density)
                         * size_moment(2 - q, low, high)
                         / size_moment(3 - q, low, high))
        print(q, minimum_um, f"{area_per_mass:.4f} m^2/kg",
              f"{area_tau / area_per_mass:.4e} kg")
```

## Review disposition

I read the [December 14 workflow report](https://github.com/gando-code/rspheres/blob/5c435677741fb227c6b7a4789964887b7c892294/reports/latest.json) and [December 13 editorial note](2026-12-13-gaia-encounter-selection.md) first. All ten bibliographic queries completed. The recurring 02, 06 and 09 results were previously reviewed. Primary observatory, mission and publication checks found no further material change for 01–02, 04 and 06–10 or to a sponsorship route.

The workflow publication changed only its report from the preceding editorial commit. I used the identical source tree from that commit for the offline December 14 run. All six unit tests passed. Running `python3 -m rspheres --date 2026-12-14 --vary-stress-by-date --output outputs/editorial-2026-12-14.json` matched the ten published threat benchmarks, ten recovery cases, reference cases, stress seed and follow-up benchmark exactly. The new arithmetic was executed separately. The crossmatch and time-dependent dust and crop replays remain proposed.
