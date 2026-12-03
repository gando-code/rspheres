"""Controlled synthetic follow-up benchmark with fixed per-scenario effort.

The scores below are abstract measurement proxies. They are not astrometry,
orbital elements, fitted probabilities, or a simulation of a particular survey.
"""

from dataclasses import dataclass
from hashlib import sha256
from random import Random
from statistics import mean

from .contracts import Observation, actionable
from .models import AU, DAY


@dataclass(frozen=True)
class Case:
    group: int
    impact: bool
    days: float
    first: Observation
    family_clue: float
    confirmation: Observation
    separated: Observation


def cases(seed: int, size: int) -> list[Case]:
    if size < 40 or size % 4:
        raise ValueError("case count must be a multiple of four and at least 40")
    rng = Random(seed)
    results = []
    for group in range(4):
        for index in range(size // 4):
            impact = group != 3 and index < (size // 8 if group == 2 else 3 * size // 40)
            signal = (0.6 if impact else 0.25) + rng.gauss(0, 0.18)
            time_left = rng.uniform(0.18, 0.85) * AU / (rng.uniform(30, 100) * 1000) / DAY
            sunward_bias = -0.17 if group == 1 else 0.0
            family = (0.28 if group == 2 and impact else 0.03) + rng.gauss(0, 0.16)
            if group == 3 and rng.random() < 0.35:
                family += 0.27
            frame = "synthetic-projection-v1"
            results.append(Case(
                group, impact, time_left,
                Observation("optical-a", "a", 0.0, frame, signal + sunward_bias, 0.18),
                family,
                Observation("optical-b", "b", rng.uniform(2, 10), frame,
                            signal + rng.gauss(0, 0.15), 0.15),
                Observation("infrared-proxy", "c", rng.uniform(1, 5), frame,
                            signal + rng.gauss(0, 0.10), 0.10),
            ))
    rng.shuffle(results)
    return results


def follow_up(catalogue: list[Case], budget: int, family_weight: float,
              separated: bool, deployment_days: float) -> tuple[list[int], int]:
    ranked = sorted(range(len(catalogue)), key=lambda index: (
        catalogue[index].first.score + family_weight * catalogue[index].family_clue
    ), reverse=True)
    successes = [0] * len(catalogue)
    false_alerts = 0
    for index in ranked[:budget]:
        case = catalogue[index]
        follow = case.separated if separated else case.confirmation
        if follow.score >= 0.55 and actionable((case.first, follow), effect_days=case.days,
                                               decision_days=1, deploy_days=deployment_days):
            successes[index] = int(case.impact)
            false_alerts += int(not case.impact)
    return successes, false_alerts


def evaluate(seed: int, size: int) -> dict:
    data = cases(seed, size)
    total_hits = sum(case.impact for case in data)
    budget = size // 5
    output = {}
    for deployment in (3, 14, 90):
        baseline, false_baseline = follow_up(data, budget, 0, False, deployment)
        family, false_family = follow_up(data, budget, 0.8, False, deployment)
        separated, false_separated = follow_up(data, budget, 0, True, deployment)
        upgraded, false_upgraded = follow_up(data, budget, 0.8, True, deployment)
        deltas = [
            after - before
            for case, before, after in zip(data, baseline, upgraded)
            if case.impact
        ]
        rng = Random(f"paired:{seed}:{deployment}")
        resamples = sorted(mean(rng.choices(deltas, k=len(deltas))) for _ in range(400))
        baseline_misses = total_hits - sum(baseline)
        relative = (sum(upgraded) - sum(baseline)) / max(baseline_misses, 1)
        output[str(deployment)] = {
            "attempted_followups_per_arm": budget,
            "impact_cases": total_hits,
            "true_alerts": [sum(baseline), sum(family), sum(separated), sum(upgraded)],
            "false_alerts": [false_baseline, false_family, false_separated, false_upgraded],
            "relative_miss_reduction": relative,
            "paired_absolute_recall_gain_95_bootstrap": [resamples[10], resamples[389]],
            "synthetic_gate_met": (relative >= 0.25 and resamples[10] > 0
                                   and false_upgraded <= false_baseline),
        }
    return {
        "dataset_sha256": sha256(repr(data).encode()).hexdigest(),
        "synthetic_cases": size,
        "arm_order": ["optical", "optical_plus_family", "separated", "separated_plus_family"],
        "limits": "Equal attempt budgets. False alerts compared, not matched by tuning. "
                  "Bootstrap is conditional on this synthetic generator.",
        "deployment_days": output,
    }
