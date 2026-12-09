import flet as ft

from src.models import SizingResult, SystemParameters
from src.ui.components import (
    BORDER_SUBTLE,
    ORANGE_PRIMARY,
    ORANGE_SOFT,
    SURFACE_WHITE,
    TEXT_DARK,
    TEXT_LIGHT,
    TEXT_MUTED,
)


def format_angka(nilai: float) -> str:
    teks = f"{nilai:,.1f}"
    return teks.rstrip("0").rstrip(".") if "." in teks else teks


def bungkus_kartu(konten: ft.Control, tinggi: int | None = None) -> ft.Container:
    return ft.Container(
        bgcolor=SURFACE_WHITE,
        border_radius=16,
        padding=ft.Padding(18, 16, 18, 16),
        expand=True,
        height=tinggi,
        border=ft.Border.all(1, BORDER_SUBTLE),
        shadow=ft.BoxShadow(
            spread_radius=0,
            blur_radius=12,
            color="black,0.03",
            offset=ft.Offset(0, 4),
        ),
        content=konten,
    )


def judul_kartu(judul: str, subjudul: str) -> ft.Column:
    return ft.Column(
        [
            ft.Text(judul, size=15, weight=ft.FontWeight.BOLD, color=TEXT_DARK),
            ft.Text(subjudul, size=11, color=TEXT_LIGHT),
        ],
        spacing=1,
    )


def build_ringkasan_card(hasil: SizingResult) -> ft.Container:
    data_chart = [
        ("Energi Harian", hasil.daily_energy_wh, "Wh/hari"),
        ("Kebutuhan PV", hasil.pv_required_wp, "Wp"),
        ("Baterai", hasil.battery_capacity_wh, "Wh"),
        ("Inverter", hasil.inverter_recommended_w, "W"),
    ]
    nilai_maksimal = max((nilai for _, nilai, _ in data_chart), default=0) or 1
    daftar_bar = []
    for label, nilai, satuan in data_chart:
        daftar_bar.append(
            ft.Column(
                [
                    ft.Row(
                        [
                            ft.Text(label, size=12, color=TEXT_MUTED),
                            ft.Text(f"{format_angka(nilai)} {satuan}", size=12, weight=ft.FontWeight.W_600, color=TEXT_DARK),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.ProgressBar(
                        value=max(min(nilai / nilai_maksimal, 1), 0),
                        color=ORANGE_PRIMARY,
                        bgcolor=ORANGE_SOFT,
                        bar_height=8,
                        border_radius=4,
                    ),
                ],
                spacing=4,
            )
        )
    return bungkus_kartu(
        ft.Column(
            [judul_kartu("Ringkasan Sizing", "Perbandingan kapasitas hasil perhitungan"), ft.Container(height=2), *daftar_bar],
            spacing=12,
        ),
        tinggi=250,
    )


def baris_rekomendasi(icon, nama: str, nilai: str) -> ft.Row:
    return ft.Row(
        [
            ft.Container(
                width=30,
                height=30,
                border_radius=8,
                bgcolor=ORANGE_SOFT,
                alignment=ft.Alignment(0, 0),
                content=ft.Icon(icon, size=16, color=ORANGE_PRIMARY),
            ),
            ft.Column(
                [
                    ft.Text("Rekomendasi", size=10, color=TEXT_LIGHT),
                    ft.Text(nama, size=13, weight=ft.FontWeight.W_600, color=TEXT_DARK),
                ],
                spacing=0,
                expand=True,
            ),
            ft.Text(nilai, size=16, weight=ft.FontWeight.BOLD, color=TEXT_DARK),
        ],
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=8,
    )


def build_rekomendasi_card(hasil: SizingResult, parameter: SystemParameters) -> ft.Container:
    return bungkus_kartu(
        ft.Column(
            [
                judul_kartu("Rekomendasi Komponen", "Spesifikasi minimum berdasarkan hasil sizing"),
                ft.Container(height=2),
                baris_rekomendasi(ft.Icons.SOLAR_POWER_ROUNDED, "Panel Surya", f"{hasil.panel_count} × {format_angka(parameter.panel_power_wp)} Wp"),
                baris_rekomendasi(ft.Icons.BATTERY_CHARGING_FULL_ROUNDED, "Baterai", f"≥ {format_angka(hasil.battery_capacity_wh)} Wh"),
                baris_rekomendasi(ft.Icons.ELECTRICAL_SERVICES_ROUNDED, "Inverter", f"≥ {format_angka(hasil.inverter_recommended_w)} W"),
            ],
            spacing=12,
        ),
        tinggi=250,
    )


def blok_detail(judul: str, baris: list[str]) -> ft.Column:
    return ft.Column(
        [ft.Text(judul, size=13, weight=ft.FontWeight.W_600, color=TEXT_DARK), *[ft.Text(b, size=12, color=TEXT_MUTED) for b in baris]],
        spacing=2,
    )


def build_detail_card(hasil: SizingResult, parameter: SystemParameters) -> ft.Container:
    detail_energi = blok_detail("Energi Harian", [
        "= total konsumsi energi per hari",
        f"= {format_angka(hasil.daily_energy_wh)} Wh/hari",
    ])
    detail_pv = blok_detail("Kebutuhan PV", [
        "= Energi Harian / (PSH × Derating Factor)",
        f"= {format_angka(hasil.daily_energy_wh)} / ({format_angka(parameter.psh_hours)} × {format_angka(parameter.derating)})",
        f"= {format_angka(hasil.pv_required_wp)} Wp",
    ])
    detail_panel = blok_detail("Jumlah Panel", [
        "= ceil(Kebutuhan PV / Kapasitas Panel)",
        f"= ceil({format_angka(hasil.pv_required_wp)} / {format_angka(parameter.panel_power_wp)})",
        f"= {hasil.panel_count} panel",
    ])
    detail_baterai = blok_detail("Kapasitas Baterai", [
        "= (Energi Harian × Otonomi) / (DoD × Efisiensi Baterai)",
        f"= ({format_angka(hasil.daily_energy_wh)} × {format_angka(parameter.autonomy_days)}) / ({format_angka(parameter.dod)} × {format_angka(parameter.battery_efficiency)})",
        f"= {format_angka(hasil.battery_capacity_wh)} Wh",
    ])
    detail_inverter = blok_detail("Kapasitas Inverter", [
        "= Daya Puncak × Margin Inverter",
        f"= {format_angka(hasil.peak_load_w)} × {format_angka(parameter.inverter_margin)}",
        f"= {format_angka(hasil.inverter_recommended_w)} W",
    ])
    detail_dua_kolom = ft.ResponsiveRow(
        [
            ft.Container(
                col={"xs": 12, "md": 6},
                content=ft.Column([detail_energi, detail_panel, detail_inverter], spacing=12),
            ),
            ft.Container(
                col={"xs": 12, "md": 6},
                content=ft.Column([detail_pv, detail_baterai], spacing=12),
            ),
        ],
        spacing=16,
        run_spacing=12,
    )
    return bungkus_kartu(
        ft.ExpansionTile(
            title=ft.Text("Detail Perhitungan", size=15, weight=ft.FontWeight.BOLD, color=TEXT_DARK),
            subtitle=ft.Text("Lihat formula dan proses sizing", size=11, color=TEXT_LIGHT),
            expanded=False,
            controls_padding=ft.Padding(0, 8, 0, 4),
            controls=[detail_dua_kolom],
        )
    )


def build_extra_results(hasil: SizingResult, parameter: SystemParameters) -> ft.Column:
    """Gabungkan ringkasan + rekomendasi + detail."""
    kartu_ringkasan = build_ringkasan_card(hasil)
    kartu_rekomendasi = build_rekomendasi_card(hasil, parameter)
    kartu_detail = build_detail_card(hasil, parameter)
    baris_atas = ft.ResponsiveRow(
        [
            ft.Container(content=kartu_ringkasan, col={"xs": 12, "md": 6}),
            ft.Container(content=kartu_rekomendasi, col={"xs": 12, "md": 6}),
        ],
        spacing=12,
        run_spacing=12,
    )
    return ft.Column([baris_atas, kartu_detail], spacing=12)


def build_note_card() -> ft.Container:
    return ft.Container(
        bgcolor=ORANGE_SOFT,
        border_radius=12,
        border=ft.Border.all(1, BORDER_SUBTLE),
        padding=ft.Padding(16, 12, 16, 12),
        content=ft.Row(
            [
                ft.Icon(ft.Icons.LIGHTBULB_OUTLINE_ROUNDED, size=20, color=ORANGE_PRIMARY),
                ft.Column(
                    [
                        ft.Text("💡 Catatan Sizing", size=13, weight=ft.FontWeight.BOLD, color=ORANGE_PRIMARY),
                        ft.Text(
                            "Hasil perhitungan merupakan estimasi berdasarkan parameter sistem yang dimasukkan. Untuk implementasi aktual, kapasitas komponen perlu mempertimbangkan variasi beban, kondisi lingkungan, temperatur, serta spesifikasi komponen yang tersedia.",
                            size=12,
                            color=TEXT_DARK,
                        ),
                    ],
                    spacing=4,
                    expand=True,
                ),
            ],
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.START,
        ),
    )
