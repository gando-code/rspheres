"""Command-line runner for benchmarks and the daily research record."""

import argparse
from datetime import date, datetime, timezone
import json
from pathlib import Path
import platform

from .benchmark import evaluate
from .models import reference_cases, sweep
from .recovery import stress
from .research import lookup


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", type=date.fromisoformat,
                        default=datetime.now(timezone.utc).date())
    parser.add_argument("--seed", type=int, default=20261203)
    parser.add_argument("--samples", type=int, default=1000)
    parser.add_argument("--cases", type=int, default=4000)
    parser.add_argument("--vary-stress-by-date", action="store_true")
    parser.add_argument("--research", action="store_true", help="Query current Crossref metadata")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.samples < 20 or args.cases < 40 or args.cases % 4:
        parser.error("use at least 20 samples and a case count divisible by four (minimum 40)")
    stress_seed = args.seed + args.date.toordinal() if args.vary_stress_by_date else args.seed
    report = {
        "schema": 1, "date_utc": args.date.isoformat(), "seed": args.seed,
        "python": platform.python_version(), "stress_seed": stress_seed, "samples_per_model": args.samples,
        "classification": "synthetic_research_only", "reference_cases": reference_cases(),
        "threat_benchmarks": sweep(stress_seed, args.samples),
        "recovery_stress": stress(stress_seed, args.samples),
        "follow_up_benchmark": evaluate(args.seed, args.cases),
        "literature": lookup(args.date) if args.research else {"status": "not_requested"},
    }
    body = json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.output is None:
        print(body, end="")
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        temporary = args.output.with_name(args.output.name + ".tmp")
        temporary.write_text(body, encoding="utf-8")
        temporary.replace(args.output)


if __name__ == "__main__":
    main()
