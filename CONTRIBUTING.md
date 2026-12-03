# Contributing

Open a scoped pull request and explain the hypothesis, exactly how it can fail, and how you verified the change. Include SI units or explicitly declared dimensionless conventions, provenance for cited data, affected work package IDs, and reproducible commands. Changes to ranking or filtering need a fixed-workload comparison.

```sh
python3 -m unittest discover -s tests -v
python3 -m rspheres --date 2026-12-03 --output outputs/verify.json
git diff --check
```

List new dependencies and their licenses before introducing them. Submit material you can license and record the origin of reused code or data. Include a signed-off commit (`git commit -s`) when your contribution process requires a Developer Certificate of Origin statement. Keep access credentials, restricted datasets and the private source PDF out of commits.
