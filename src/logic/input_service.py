"""Business logic untuk parsing input mentah (string)."""

from src.logic.sizing_service import calculate_sizing
from src.logic.validation import normalize_numeric_input
from src.models import LoadItem, SizingResult, SystemParameters

KEYS_BEBAN = ("name", "power", "qty", "hours")
KEYS_PARAMETER = ("psh", "derating", "panel_power", "autonomy", "dod", "batt_eff", "inverter_margin")


def parse_angka(value: str) -> float:
    try:
        return float(normalize_numeric_input(value or ""))
    except (ValueError, TypeError):
        return 0.0


def parse_bulat(value: str) -> int:
    try:
        return int(float(normalize_numeric_input(value or "")))
    except (ValueError, TypeError):
        return 0


def build_load_items(input_beban_mentah: list[dict[str, str]]) -> list[LoadItem]:
    items = []
    for baris in input_beban_mentah:
        # Skip completely empty rows (template)
        if all(not (baris.get(k) or "").strip() for k in KEYS_BEBAN):
            continue
        items.append(LoadItem(
            name=(baris.get("name") or "").strip(),
            power_w=parse_angka(baris.get("power", "")),
            quantity=parse_bulat(baris.get("qty", "")),
            hours_per_day=parse_angka(baris.get("hours", "")),
        ))
    return items


def build_params(input_parameter_mentah: dict[str, str]) -> SystemParameters:
    return SystemParameters(
        psh_hours=parse_angka(input_parameter_mentah.get("psh", "")),
        derating=parse_angka(input_parameter_mentah.get("derating", "")),
        panel_power_wp=parse_angka(input_parameter_mentah.get("panel_power", "")),
        autonomy_days=parse_angka(input_parameter_mentah.get("autonomy", "")),
        dod=parse_angka(input_parameter_mentah.get("dod", "")),
        battery_efficiency=parse_angka(input_parameter_mentah.get("batt_eff", "")),
        inverter_margin=parse_angka(input_parameter_mentah.get("inverter_margin", "")),
    )


def find_empty_fields(
    input_beban_mentah: list[dict[str, str]],
    input_parameter_mentah: dict[str, str],
) -> dict:
    """Kembalikan lokasi field kosong untuk dipetakan ke error_text di UI."""
    beban_kosong: list[tuple[int, str]] = []
    for idx, baris in enumerate(input_beban_mentah):
        # Skip completely empty rows (template)
        if all(not (baris.get(k) or "").strip() for k in KEYS_BEBAN):
            continue
        for kunci in KEYS_BEBAN:
            if not (baris.get(kunci) or "").strip():
                beban_kosong.append((idx, kunci))
    parameter_kosong: list[str] = [k for k in KEYS_PARAMETER if not (input_parameter_mentah.get(k) or "").strip()]
    return {"loads": beban_kosong, "params": parameter_kosong}


def sizing_from_raw(
    input_beban_mentah: list[dict[str, str]],
    input_parameter_mentah: dict[str, str],
) -> SizingResult:
    """Parse + validasi + hitung. Raise ValueError dengan pesan dari validation.py."""
    daftar_beban = build_load_items(input_beban_mentah)
    parameter_sistem = build_params(input_parameter_mentah)
    return calculate_sizing(daftar_beban, parameter_sistem)
