"""Observation contracts and evidence gates for local simulations."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Observation:
    instrument: str
    lineage: str
    time_days: float
    frame: str
    score: float
    sigma: float

    def __post_init__(self) -> None:
        if not (self.instrument and self.lineage and self.frame == "synthetic-projection-v1"):
            raise ValueError("instrument, lineage and declared model frame are required")
        if not all(map(isfinite, (self.time_days, self.score, self.sigma))) or self.sigma <= 0:
            raise ValueError("observation values must be finite and uncertainty positive")


def actionable(observations: tuple[Observation, ...], *, effect_days: float,
               decision_days: float, deploy_days: float) -> bool:
    """Check causal time and independent provenance before a modeled response."""
    if not all(isfinite(value) and value >= 0 for value in
               (effect_days, decision_days, deploy_days)):
        raise ValueError("effect, decision and deployment must be finite and nonnegative")
    return (
        len({item.instrument for item in observations}) >= 2
        and len({item.lineage for item in observations}) >= 2
        and max(item.time_days for item in observations) + decision_days + deploy_days < effect_days
    )
