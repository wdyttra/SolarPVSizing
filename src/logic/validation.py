from src.models import LoadItem, SystemParameters

PESAN_FIELD_KOSONG = "Field kosong. Pastikan semua field Beban dan Parameter terisi dengan lengkap."


def normalize_numeric_input(value: str) -> str:
    """Normalize numeric input by replacing comma with dot for decimal separator"""
    if value and "," in value:
        return value.replace(",", ".")
    return value


def get_error_message(exc: Exception) -> str:
    """Ambil pesan error untuk banner. ponytail: parsing sudah di input_service.py (return 0.0), jadi branch invalid literal tidak perlu; kembalikan jika parsing dilempar lagi."""
    return str(exc)


def validate_load(item: LoadItem) -> list[str]:
    errors: list[str] = []
    if not item.name.strip():
        errors.append("Nama perangkat wajib diisi.")
    if item.power_w <= 0:
        errors.append("Daya perangkat harus lebih dari 0 W.")
    if item.quantity <= 0:
        errors.append("Jumlah perangkat harus lebih dari 0.")
    if not (0 < item.hours_per_day <= 24):
        errors.append("Jam penggunaan harus > 0 dan <= 24 jam/hari.")
    return errors


def validate_system(params: SystemParameters) -> list[str]:
    errors: list[str] = []
    if params.psh_hours <= 0:
        errors.append("PSH harus lebih dari 0.")
    if not (0 < params.derating <= 1):
        errors.append("Derating harus berada pada 0 < x <= 1.")
    if params.panel_power_wp <= 0:
        errors.append("Daya panel harus lebih dari 0 Wp.")
    if params.autonomy_days < 0:
        errors.append("Autonomy tidak boleh negatif.")
    if not (0 < params.dod <= 1):
        errors.append("DoD harus berada pada 0 < x <= 1.")
    if not (0 < params.battery_efficiency <= 1):
        errors.append("Efisiensi baterai harus berada pada 0 < x <= 1.")
    if params.inverter_margin < 1:
        errors.append("Margin inverter harus >= 1.")
    return errors
