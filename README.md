# RSpheres

RSpheres is a public research and reproducibility program for rare cosmic hazards, observation limits, and continuity of essential services. Mobility Moves, LLC is organizing the initial study.

**Start with the [sponsor brief](docs/01-sponsor-brief.md) or the [reproducible baseline](reports/baseline-2026-12-03.json).** The first 4,000-case synthetic study did not meet its funding gate. It identified a testable observing-geometry question and a reason to defer supplemental fragment scoring.

```sh
python3 -m unittest discover -s tests -v
python3 -m rspheres --date 2026-12-03 --output outputs/replay.json
python3 -m rspheres --research --vary-stress-by-date --output outputs/research.json
```

Python 3.11+ and the standard library are sufficient. The offline run uses no external datasets or credentials. Live metadata retrieval uses the Crossref API. For automation, an institutional contact may be supplied through the optional `CROSSREF_MAILTO` repository variable. Use `--help` for options.

## Collaboration packet

| Document | Purpose |
|---|---|
| [01 · Sponsor brief](docs/01-sponsor-brief.md) | Pilot ask, achieved baseline, benefit, scope and exit |
| [02 · Scientific baseline and capabilities](docs/02-capabilities.md) | Ten work packages with mechanisms, quantified screens, recovery interfaces, and disconfirming tests |
| [03 · Verification architecture](docs/03-architecture.md) | Observable-first architecture, interface contract, scaling and numerical limitations |
| [04 · Preregistration and 120-day roadmap](docs/04-validation.md) | Held-out protocol, acceptance and termination criteria |
| [05 · Partner and funding prospectus](docs/05-partners.md) | Teaming roles, institutional fit, work-order and budget |
| [06 · Governance, IP, and data plan](docs/06-governance.md) | Publication, provenance, risk ownership and approvals |
| [07 · Research baseline and operations](docs/07-research.md) | Source record, replication, daily report and failure recovery |
| [08 · Outreach kit](docs/08-outreach.md) | Drafts for observatory, university, genebank and sponsor |
| [Contribution guide](CONTRIBUTING.md) | Reproduction, data rights and contributor provenance |

Scheduled GitHub Actions target **16:23 UTC daily**, approximately **8:23 a.m. Pacific standard time / 9:23 a.m. daylight time**. The job runs all models and the metadata watch, then updates `reports/latest.json` and the [editorial queue](docs/07-research.md#github-actions-editorial-review). The exact same replay seed remains fixed for comparison; the dated stress inputs vary separately. The project is a research prototype with no authority to issue public impact alerts.

[Licenses](LICENSE.md) · [Citation metadata](CITATION.cff)
