from dataclasses import dataclass


@dataclass(frozen=True)
class LoadItem:
    name: str
    power_w: float
    quantity: int
    hours_per_day: float


@dataclass(frozen=True)
class SystemParameters:
    psh_hours: float
    derating: float
    panel_power_wp: float
    autonomy_days: float
    dod: float
    battery_efficiency: float
    inverter_margin: float


@dataclass(frozen=True)
class SizingResult:
    daily_energy_wh: float
    peak_load_w: float
    pv_required_wp: float
    panel_count: int
    battery_capacity_wh: float
    inverter_recommended_w: float
