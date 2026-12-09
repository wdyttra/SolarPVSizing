from collections.abc import Iterable
from src.models import LoadItem


def calculate_load_energy_wh(item: LoadItem) -> float:
    return item.power_w * item.quantity * item.hours_per_day


def calculate_daily_energy_wh(items: Iterable[LoadItem]) -> float:
    return sum(calculate_load_energy_wh(item) for item in items)


def calculate_peak_load_w(items: Iterable[LoadItem]) -> float:
    return sum(item.power_w * item.quantity for item in items)
