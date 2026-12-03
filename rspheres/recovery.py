"""Proposed engineering gates exercised on synthetic measurement inputs."""

from dataclasses import dataclass
from random import Random


@dataclass(frozen=True)
class Gate:
    metric: str
    unit: str
    threshold: float
    low: float
    high: float


# Design ranges are illustrative lab inputs. A high number means more capacity.
GATES = {
    "01": Gate("miss_reduction_at_equal_workload", "fraction", 0.25, 0.0, 0.45),
    "02": Gate("essential_water_after_second_disruption", "fraction of baseline", 0.80, 0.55, 1.0),
    "03": Gate("additional_comet_injection_recall", "fraction", 0.10, 0.0, 0.30),
    "04": Gate("harvest_seed_viability_after_paired_shock", "fraction of control", 0.75, 0.35, 0.95),
    "05": Gate("viable_replacement_seed_output", "fraction of target", 0.80, 0.40, 1.0),
    "06": Gate("independent_navigation_and_service_operation", "hours", 72, 24, 120),
    "07": Gate("independent_storage_and_water_service", "days", 30, 7, 45),
    "08": Gate("held_out_recovery_of_tidal_injections", "fraction at fixed false-alert budget", 0.90, 0.50, 1.0),
    "09": Gate("filtered_refuge_operation", "days", 30, 7, 60),
    "10": Gate("essential_services_restored_from_surviving_site", "fraction", 0.90, 0.2, 1.0),
}


def stress(seed: int, count: int) -> dict:
    """Count gate crossings under shared and independent stress inputs.

    Every case uses the same regional condition across sites in the shared
    version. The independent counterfactual redraws those conditions. The
    difference is a sensitivity to the input design, with no reliability claim.
    """
    results = {}
    for identifier, gate in GATES.items():
        rng = Random(f"recovery:{seed}:{identifier}")
        untested = {"shared": 0, "independent": 0}
        for _ in range(count):
            regional_a, regional_b, local_a, local_b = (rng.random() for _ in range(4))
            site_a = (regional_a + local_a) / 2
            for design, regional in (("shared", regional_a), ("independent", regional_b)):
                peak = max(site_a, (regional + local_b) / 2)
                metric = gate.low + peak * (gate.high - gate.low)
                untested[design] += metric >= gate.threshold
        results[identifier] = {
            "proposed_gate": gate.metric, "threshold": gate.threshold, "unit": gate.unit,
            "design_range": [gate.low, gate.high],
            "synthetic_pass_counts": untested, "samples": count,
        }
    return results
