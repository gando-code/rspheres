# Research baseline and operations

Reviewed for the initial December 3, 2026 package. Sources show the support or limit of a test. They do not validate every extension in the capability catalog.

| Capability | Source anchor |
|---|---|
| 01 | [Rubin alert documentation](https://rubinobservatory.org/for-scientists/data-products/alerts-and-brokers), [NASA NEO Surveyor](https://science.nasa.gov/mission/neo-surveyor/), [NASA 3I/ATLAS](https://science.nasa.gov/solar-system/comets/3i-atlas/) |
| 02 | [NASA Shoemaker–Levy 9 disruption and impact chronology](https://nssdc.gsfc.nasa.gov/planetary/comet_body.html), [ESA Hera at Didymos, November 2026](https://www.esa.int/articles/about-us/directorates/operations/space-safety/hera/hera-spacecraft-in-rectangular-orbit-around-target-asteroids) |
| 03 | [Gaia DR3 stellar-encounter analysis](https://bailer-jones.www3.mpia.de/stellar_encounters_gdr3/stellar_encounters_gdr3.pdf) |
| 04 | [Terrestrial Effects of Nearby Supernovae and Gamma-Ray Bursts](https://doi.org/10.1146/annurev-nucl-121423-101055), [NASA ozone model record](https://ntrs.nasa.gov/citations/20050179464) |
| 05 | [ESA/Webb planet-shattering collisions, 2026](https://esawebb.org/news/weic2618/), [FAO Svalbard Global Seed Vault](https://www.fao.org/plant-treaty/areas-of-work/the-multilateral-system/svalbard/en) |
| 06 | [NASA Roman rogue-planet survey rationale](https://science.nasa.gov/mission/roman-space-telescope/exoplanets/) |
| 07 | [Hypervelocity white dwarfs in Gaia](https://doi.org/10.3847/1538-4357/aad55b) |
| 08 | [2026 Gaia extended dark object lensing forecast](https://doi.org/10.1088/1475-7516/2026/09/072), [JPL ephemerides](https://ssd.jpl.nasa.gov/ephem.html) |
| 09 | [Accreting pulsars among ultraluminous X-ray sources](https://pmc.ncbi.nlm.nih.gov/articles/PMC7447115/) |
| 10 | [Ingoing Vaidya solution and trapped surfaces](https://arxiv.org/abs/0809.2213), [Cosmological horizon distinctions](https://doi.org/10.1071/as03040), [DESI Lyman-alpha 2026 update](https://www.desi.lbl.gov/2026/07/30/new-desi-dr2-lyman-alpha-results-shed-light-on-dark-energy/) |
| Evidence exchange | [IVOA VOEvent 2.1, April 2026](https://www.ivoa.net/documents/VOEvent/20260429/REC-VOEvent-2.1.html), [NASA CNEOS](https://cneos.jpl.nasa.gov/about/cneos.html) |

## Daily operations

GitHub's scheduled workflow on the default branch runs the offline tests, reruns the fixed synthetic benchmark, varies the stress sweep by UTC day, and searches Crossref for DOI-bearing candidates per capability. The numerical run updates the machine-readable report, preserved in Git history. Source lookup receives up to 15 candidate items per topic over the prior 30 days. Missing, offline, rate-limited and no-match conditions are represented explicitly. The report is an automated intake covering part of the literature. The editorial queue below provides additional arXiv and mission links, since recent work may lack a matching Crossref deposit. [Crossref access policy](https://www.crossref.org/documentation/retrieve-metadata/rest-api/access-and-authentication)

Run offline anytime with `python3 -m rspheres --date 2026-12-03`. To rerun daily via GitHub, use the workflow's manual dispatch on the default branch. Scheduled jobs may be delayed. If automated commits are blocked, check workflow permission, branch rules and run logs. A manual run with `--research --vary-stress-by-date` records evidence even when GitHub rejects a push. Public GitHub repository schedules can be disabled after inactivity. [GitHub schedule behavior](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)

Editorial updates belong in a reviewed dated research note. Record primary-source URL, retrieval date, what changed, source model assumptions, affected work packages, and how to reproduce any revised result. Do not promote a title match into a scientific finding.

## GitHub Actions editorial review

The [daily workflow](../.github/workflows/daily.yml) runs the ten simulations and writes `reports/latest.json` and `reports/editorial-queue.json` to the default branch. The queue adds arXiv category feeds and link checks on official Rubin, ESA, MPC, Roman and NASA pages to the existing Crossref intake. Its source status and response hashes are provenance. A listing is a lead for review. An HTTP failure or an empty queue gives no finding about the literature. Official pages are sampled for matching links and can change independently of the scientific record.

Read the daily report and the most recent editorial note before opening leads. The queue retains recently seen links for fourteen days and suppresses exact links cited in the latest fourteen editorial notes. Links with alternate identifiers can still repeat. Review publication and instrument provenance, confirm scope, and rerun the relevant model or proposed check with reproducible inputs. Publish a dated `docs/research-updates/` Markdown note only when verified primary evidence changes a benchmark, assumption, capability gate or sponsorship path. The existing Verify workflow runs on a reviewer’s commit. Automated runs publish candidate metadata and synthetic simulation results. Editorial decisions, institutional replies and outreach are handled by a person. The process has no email or paid service credentials.

The run summary shows collection gaps. A provider that remains unavailable on two report dates is flagged. The run fails after publishing diagnostics if all configured arXiv feeds remain unavailable across separate report dates. Use [GitHub Actions](https://github.com/gando-code/rspheres/actions) to inspect a run and the default branch's `reports/` directory to find its output.

To replay locally after generating the daily report, run `python3 -m rspheres.editorial`. It uses Python 3.11+ and public endpoints. GitHub allows manual workflow dispatch from the Actions page.
