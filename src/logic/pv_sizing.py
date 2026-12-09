import math


def calculate_pv_required_wp(
    daily_energy_wh: float,
    psh_hours: float,
    derating: float,
) -> float:
    return daily_energy_wh / (psh_hours * derating)


def calculate_panel_count(pv_required_wp: float, panel_power_wp: float) -> int:
    return math.ceil(pv_required_wp / panel_power_wp)


def calculate_battery_capacity_wh(
    daily_energy_wh: float,
    autonomy_days: float,
    dod: float,
    battery_efficiency: float,
) -> float:
    return (daily_energy_wh * autonomy_days) / (dod * battery_efficiency)


def calculate_inverter_recommended_w(
    peak_load_w: float,
    inverter_margin: float,
) -> float:
    return peak_load_w * inverter_margin
