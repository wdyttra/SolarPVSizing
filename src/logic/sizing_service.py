from collections.abc import Sequence

from src.logic.load_calculation import calculate_daily_energy_wh, calculate_peak_load_w
from src.logic.pv_sizing import (
    calculate_battery_capacity_wh,
    calculate_inverter_recommended_w,
    calculate_panel_count,
    calculate_pv_required_wp,
)
from src.logic.validation import validate_load, validate_system
from src.models import LoadItem, SizingResult, SystemParameters


def calculate_sizing(
    loads: Sequence[LoadItem],
    params: SystemParameters,
) -> SizingResult:
    errors = validate_system(params)
    for item in loads:
        errors.extend(validate_load(item))

    if not loads:
        errors.append("Minimal satu beban harus ditambahkan.")

    if errors:
        raise ValueError("\n".join(errors))

    daily_energy = calculate_daily_energy_wh(loads)
    peak_load = calculate_peak_load_w(loads)
    pv_required = calculate_pv_required_wp(
        daily_energy, params.psh_hours, params.derating
    )
    panel_count = calculate_panel_count(pv_required, params.panel_power_wp)
    battery = calculate_battery_capacity_wh(
        daily_energy,
        params.autonomy_days,
        params.dod,
        params.battery_efficiency,
    )
    inverter = calculate_inverter_recommended_w(
        peak_load, params.inverter_margin
    )

    return SizingResult(
        daily_energy_wh=daily_energy,
        peak_load_w=peak_load,
        pv_required_wp=pv_required,
        panel_count=panel_count,
        battery_capacity_wh=battery,
        inverter_recommended_w=inverter,
    )
