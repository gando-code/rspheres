"""Analytic screens in SI and explicitly labeled dimensionless scenario models."""

from dataclasses import dataclass
from math import cos, exp, log1p, pi, sqrt
from random import Random
from statistics import median
from typing import Callable

G = 6.67430e-11
C = 299_792_458
AU = 149_597_870_700
PC = 648_000 * AU / pi
DAY = 86_400
YEAR = 365.25 * DAY
SUN = 1.98847e30
SUN_RADIUS = 6.957e8
JUPITER = 1.89813e27


@dataclass(frozen=True)
class Model:
    identifier: str
    query: str
    terms: tuple[tuple[str, ...], tuple[str, ...]]
    metric: str
    assumption: str
    sample: Callable[[Random], float]


def impact_energy_j(diameter_m: float, density: float, speed_m_s: float) -> float:
    return density * pi * diameter_m**3 * speed_m_s**2 / 12


def paired_comet_kicks(rng: Random) -> float:
    # Paired phase witness, rather than an Oort-cloud orbit integrator.
    phase = rng.uniform(0, 2 * pi)
    alignment = rng.uniform(0, 2 * pi)
    x = rng.uniform(0, 1)
    kick_a = 0.15 * cos(phase)
    kick_b = 0.15 * cos(phase + alignment)
    threshold = 0.10
    return float(x + kick_a + kick_b < threshold) - float(
        min(x, x + kick_a, x + kick_b) < threshold
    )


def fragment_union(rng: Random) -> float:
    # A common geometric gate creates correlated fragment encounters.
    crossing = rng.uniform(0.01, 0.10)
    conditional = rng.uniform(0.01, 0.15)
    count = rng.randint(3, 30)
    joint = crossing * (1 - (1 - conditional)**count)
    independent = 1 - (1 - crossing * conditional)**count
    return independent - joint


def stellar_impact_ratio(rng: Random) -> float:
    white_dwarf_mass = rng.uniform(0.4, 1.2) * SUN
    speed = rng.uniform(600, 1500) * 1000
    deposit_fraction = rng.uniform(0.01, 1)
    binding_scale = 3 * G * SUN**2 / (5 * SUN_RADIUS)
    return deposit_fraction * white_dwarf_mass * speed**2 / (2 * binding_scale)


def shell_mass(radius_m: float) -> float:
    return radius_m * C**2 / (2 * G)


MODELS = (
    Model("01", "sunward near Earth object interstellar asteroid detection infrared",
          (("asteroid", "comet", "interstellar"), ("survey", "detect", "orbit")),
          "ballistic_transit_days", "Radial constant-speed path, with first detection at 0.2–0.8 AU.",
          lambda r: r.uniform(0.2, 0.8) * AU / (r.uniform(30, 100) * 1000) / DAY),
    Model("02", "comet tidal fragmentation fragment train correlated orbital breakup",
          (("comet", "asteroid", "planetary"), ("fragment", "disrupt", "breakup")),
          "independent_minus_correlated_union_fraction",
          "Synthetic common encounter gate; this is not a population probability.",
          fragment_union),
    Model("03", "stellar flyby Oort cloud comet injection passing stars galactic tide",
          (("oort", "comet"), ("flyby", "stellar", "galactic")),
          "paired_only_minus_independent_crossing_indicator",
          "Illustrative normalized phase map with matched initial conditions and arbitrary kicks.",
          paired_comet_kicks),
    Model("04", "gamma ray burst supernova atmospheric ozone depletion recovery ionization",
          (("ozone", "atmosphere"), ("gamma", "supernova", "ioniz")),
          "normalized_damage_after_second_pulse",
          "Linear exponential memory; both pulses contribute 0.6 of threshold; no chemistry.",
          lambda r: 0.6 * (1 + exp(-r.uniform(0, 3)))),
    Model("05", "exozodiacal dust planetesimal collisions debris extinction",
          (("dust", "debris"), ("collision", "extinction", "planetesimal")),
          "dust_mass_kg", "Uniform absorbing screen of radius 1 AU with variable mass opacity.",
          lambda r: pi * AU**2 * -log1p(-r.uniform(0.05, 0.30)) / r.uniform(500, 2000)),
    Model("06", "free floating binary planet microlensing planet exchange dynamical scattering",
          (("planet",), ("floating", "scattering", "exchange", "microlensing")),
          "max_component_kick_bound_m_s",
          "Prescribed two point masses, straight paths and worst aligned impulses in a plane.",
          lambda r: 2 * G * JUPITER / (r.uniform(10, 30) * 1000) * (
              1 / (r.uniform(0.15, 0.4) * AU) + 1 / (r.uniform(0.15, 0.4) * AU))),
    Model("07", "hypervelocity white dwarf main sequence stellar collision disruption",
          (("white dwarf", "stellar"), ("hypervelocity", "collision", "disruption")),
          "assumed_deposited_to_binding_energy_ratio",
          "Uniform Sun binding approximation and arbitrary energy deposition fraction.",
          stellar_impact_ratio),
    Model("08", "extended dark matter object astrometric microlensing planetary ephemerides",
          (("dark matter", "dark object"), ("microlensing", "tidal", "ephemer")),
          "core_to_solar_tidal_scale_ratio",
          "Uniform dark core mass in solar units and radius in AU; no ephemeris residuals.",
          lambda r: r.uniform(0.1, 10) / r.uniform(50, 200)**3),
    Model("09", "ultraluminous X-ray binary precession beam hard X-ray accretion duty cycle",
          (("x-ray", "x ray", "ultraluminous"), ("binary", "beam", "precess")),
          "annual_incident_fluence_j_m2",
          "Apparent luminosity 1e32 W, distance 1–30 pc, duty cycle 0.05–1; no dose model.",
          lambda r: 1e32 * YEAR * r.uniform(0.05, 1) / (4 * pi * (r.uniform(1, 30) * PC)**2)),
    Model("10", "ingoing null shell Vaidya trapped surface gravitational collapse",
          (("null shell", "vaidya", "trapped surface"), ("collapse", "gravitation")),
          "spherical_compactness_one_mass_kg",
          "Spherical compactness screen with radius 0.1–10 AU; no source population.",
          lambda r: shell_mass(r.uniform(0.1, 10) * AU)),
)


def sweep(seed: int, count: int) -> dict:
    if count < 20:
        raise ValueError("a sweep requires at least 20 samples per model")
    results = {}
    for model in MODELS:
        rng = Random(f"rspheres:{seed}:{model.identifier}")
        values = sorted(model.sample(rng) for _ in range(count))
        results[model.identifier] = {
            "metric": model.metric,
            "assumption": model.assumption,
            "p05_design_quantile": values[int((count - 1) * 0.05)],
            "median": median(values),
            "p95_design_quantile": values[int((count - 1) * 0.95)],
            "mean": sum(values) / count,
        }
    return results


def reference_cases() -> dict:
    return {
        "impact_energy_j": impact_energy_j(1000, 1500, 60_000),
        "half_au_at_60_km_s_days": 0.5 * AU / 60_000 / DAY,
        "paired_damage_proxy": 0.6 * (1 + exp(-0.25)),
        "ten_percent_dust_screen_kg": pi * AU**2 * -log1p(-0.10) / 1000,
        "white_dwarf_focused_contact_au": SUN_RADIUS / AU * sqrt(
            1 + 2 * G * (1.6 * SUN) / (SUN_RADIUS * 1e12)),
        "dark_core_to_solar_tidal_scale_ratio": 1 / 100**3,
        "beam_j_m2_per_year": 1e32 * YEAR / (4 * pi * PC**2),
        "shell_mass_solar_at_one_au": shell_mass(AU) / SUN,
    }
