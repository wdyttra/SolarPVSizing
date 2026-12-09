import flet as ft

from src.logic.input_service import build_params, find_empty_fields, sizing_from_raw
from src.logic.validation import PESAN_FIELD_KOSONG, get_error_message, normalize_numeric_input
from src.ui.docs import open_docs
from src.ui.result_cards import build_extra_results, build_note_card
from src.ui.components import (
    BG_PAGE,
    BORDER_SUBTLE,
    ORANGE_PRIMARY,
    ORANGE_SOFT,
    RED_ERROR,
    SURFACE_WHITE,
    TEXT_DARK,
    TEXT_LIGHT,
    TEXT_MUTED,
    section_header,
    styled_field,
)


def main(page: ft.Page):
    page.title = "SunFlow PV - Solar PV Sizing"
    page.bgcolor = BG_PAGE
    page.padding = 0
    page.scroll = ft.ScrollMode.AUTO
    page.fonts = {
        "Inter": "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap"
    }
    page.theme = ft.Theme(
        font_family="Inter",
        color_scheme_seed=ORANGE_PRIMARY,
    )

    # State
    daftar_beban: list[dict[str, ft.TextField]] = []
    kolom_beban = ft.Column(spacing=6)
    kolom_hasil = ft.Column(spacing=12)
    banner_error = ft.Container(visible=False)

    # Helper untuk normalisasi input angka (koma → titik), UI doang 
    def handler_input_angka(field: ft.TextField):
        """Handle numeric input change with normalization"""
        def handler(e):
            if field.value:
                field.value = normalize_numeric_input(field.value)
            if (field.value or "").strip():
                field.error_text = None  # bersihkan alert wajib isi
            field.update()
        return handler

    # Load row helper 
    def buat_field_beban() -> dict[str, ft.TextField]:
        power_field = styled_field("Daya", width=95, suffix="W", hint_text="100")
        qty_field = styled_field("Qty", width=70, hint_text="1", suffix="unit")
        hours_field = styled_field("Durasi", width=95, suffix="jam/h", hint_text="8")
        
        # auto-convert koma ke titik
        power_field.on_change = handler_input_angka(power_field)
        qty_field.on_change = handler_input_angka(qty_field)
        hours_field.on_change = handler_input_angka(hours_field)
        
        return {
            "name": styled_field("Nama Perangkat", expand=True, hint_text="Lampu, AC, Kulkas..."),
            "power": power_field,
            "qty": qty_field,
            "hours": hours_field,
        }

    def hapus_beban(idx: int):
        def handler(_):
            if len(daftar_beban) <= 1:
                return  # Pertahankan minimal 1 baris
            daftar_beban.pop(idx)
            tampilkan_beban()
        return handler

    def tampilkan_beban():
        kolom_beban.controls.clear()
        for i, row in enumerate(daftar_beban):
            delete_btn = ft.IconButton(
                icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
                icon_size=18,
                icon_color=TEXT_LIGHT,
                tooltip="Hapus beban ini",
                on_click=hapus_beban(i),
                style=ft.ButtonStyle(
                    shape=ft.RoundedRectangleBorder(radius=8),
                ),
            )
            kolom_beban.controls.append(
                ft.Container(
                    bgcolor=SURFACE_WHITE,
                    border_radius=10,
                    padding=ft.Padding(10, 6, 6, 6),
                    border=ft.Border.all(1, BORDER_SUBTLE),
                    shadow=ft.BoxShadow(
                        spread_radius=0,
                        blur_radius=6,
                        color="black,0.02",
                        offset=ft.Offset(0, 2),
                    ),
                    content=ft.Row(
                        [
                            ft.Container(
                                width=22,
                                height=22,
                                border_radius=6,
                                bgcolor=ORANGE_SOFT,
                                alignment=ft.Alignment(0, 0),
                                content=ft.Text(
                                    f"{i + 1}",
                                    size=11,
                                    weight=ft.FontWeight.BOLD,
                                    color=ORANGE_PRIMARY,
                                ),
                            ),
                            row["name"],
                            row["power"],
                            row["qty"],
                            row["hours"],
                            delete_btn,
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=6,
                    ),
                )
            )
        page.update()

    def tambah_beban(_):
        daftar_beban.append(buat_field_beban())
        tampilkan_beban()

    # Inisialisasi baris beban awal
    first_load = buat_field_beban()
    first_load["name"].value = ""
    first_load["power"].value = ""
    first_load["qty"].value = ""
    first_load["hours"].value = ""
    daftar_beban.append(first_load)
    tampilkan_beban()

    # Parameter Fields 
    # Kolom 1
    psh = styled_field("PSH (Insolasi)", hint_text="5", suffix="jam/hari")
    panel_power = styled_field("Kapasitas Panel", hint_text="450", suffix="Wp")
    dod = styled_field("DoD Baterai", hint_text="0.8", suffix="ratio")
    batt_eff = styled_field("Efisiensi Baterai", hint_text="0.9", suffix="ratio")

    # Kolom 2
    derating = styled_field("Derating Factor", hint_text="0.8", suffix="ratio")
    autonomy = styled_field("Cadangan Otonomi", hint_text="1", suffix="hari")
    inverter_margin = styled_field("Margin Inverter", hint_text="1.25", suffix="×")
    
    for field in [psh, panel_power, dod, batt_eff, derating, autonomy, inverter_margin]:
        field.on_change = handler_input_angka(field)

    info_tip = ft.Container(
        bgcolor=ORANGE_SOFT,
        border_radius=10,
        padding=ft.Padding(10, 8, 10, 8),
        content=ft.Row(
            [
                ft.Icon(ft.Icons.LIGHTBULB_OUTLINE_ROUNDED, size=16, color=ORANGE_PRIMARY),
                ft.Column(
                    [
                        ft.Text(
                            "Tips PSH Indonesia",
                            size=10,
                            weight=ft.FontWeight.BOLD,
                            color=ORANGE_PRIMARY,
                        ),
                        ft.Text(
                            "PSH rata-rata: 4.0 - 5.5 jam/hari.",
                            size=12,
                            color=TEXT_MUTED,
                        ),
                    ],
                    spacing=1,
                    expand=True,
                ),
            ],
            spacing=6,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )

    # Kalkulasi Sizing PLTS 
    def hitung_sizing(_):
        banner_error.visible = False
        banner_error.content = None
        kolom_hasil.controls.clear()

        # Kumpulkan raw string dari UI → diolah di logic
        data_beban_mentah = [
            {
                "name": r["name"].value or "",
                "power": r["power"].value or "",
                "qty": r["qty"].value or "",
                "hours": r["hours"].value or "",
            }
            for r in daftar_beban
        ]
        data_parameter_mentah = {
            "psh": psh.value or "",
            "derating": derating.value or "",
            "panel_power": panel_power.value or "",
            "autonomy": autonomy.value or "",
            "dod": dod.value or "",
            "batt_eff": batt_eff.value or "",
            "inverter_margin": inverter_margin.value or "",
        }

        peta_parameter = {
            "psh": psh,
            "derating": derating,
            "panel_power": panel_power,
            "autonomy": autonomy,
            "dod": dod,
            "batt_eff": batt_eff,
            "inverter_margin": inverter_margin,
        }

        try:
            cek_kosong = find_empty_fields(data_beban_mentah, data_parameter_mentah)
            if cek_kosong["loads"] or cek_kosong["params"]:
                for r in daftar_beban:
                    for kk in ("name", "power", "qty", "hours"):
                        r[kk].error_text = None
                for f in peta_parameter.values():
                    f.error_text = None
                for idx, key in cek_kosong["loads"]:
                    daftar_beban[idx][key].error_text = "Wajib diisi."
                for k in cek_kosong["params"]:
                    peta_parameter[k].error_text = "Wajib diisi."
                for r in daftar_beban:
                    for fld in r.values():
                        try: fld.update()
                        except Exception: pass
                for fld in peta_parameter.values():
                    try: fld.update()
                    except Exception: pass
                raise TypeError(PESAN_FIELD_KOSONG)

            for r in daftar_beban:
                for fld in r.values():
                    fld.error_text = None
                    try: fld.update()
                    except Exception: pass
            for fld in [psh, derating, panel_power, autonomy, dod, inverter_margin, batt_eff]:
                fld.error_text = None
                try: fld.update()
                except Exception: pass

            hasil = sizing_from_raw(data_beban_mentah, data_parameter_mentah)
            parameter = build_params(data_parameter_mentah)
            kolom_hasil.controls.append(build_extra_results(hasil, parameter))
            kolom_hasil.controls.append(build_note_card())

        except (ValueError, TypeError) as exc:
            error_msg = get_error_message(exc)
            
            # Tampilkan error banner
            banner_error.visible = True
            banner_error.content = ft.Container(
                bgcolor="#FEF2F2",
                border_radius=12,
                border=ft.Border.all(1, "#FECACA"),
                padding=ft.Padding(12, 10, 12, 10),
                content=ft.Row(
                    [
                        ft.Icon(ft.Icons.ERROR_OUTLINE_ROUNDED, color=RED_ERROR, size=18),
                        ft.Text(
                            error_msg,
                            color="#991B1B",
                            size=12,
                            weight=ft.FontWeight.W_500,
                            expand=True,
                        ),
                    ],
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            )
            
        page.update()

    # Reset semua input ke default
    def reset_form(_):
        for f in [psh, derating, panel_power, autonomy, dod, inverter_margin, batt_eff]:
            f.error_text = None
        psh.value = ""
        derating.value = ""
        panel_power.value = ""
        autonomy.value = ""
        dod.value = ""
        inverter_margin.value = ""
        batt_eff.value = ""
        for f in [psh, derating, panel_power, autonomy, dod, inverter_margin, batt_eff]:
            try: f.update()
            except: pass
        daftar_beban.clear()
        first = buat_field_beban()
        first["name"].value = ""
        first["power"].value = ""
        first["qty"].value = ""
        first["hours"].value = ""
        daftar_beban.append(first)
        tampilkan_beban()
        banner_error.visible = False
        banner_error.content = None
        kolom_hasil.controls.clear()
        page.update()

    # Tombol Tambah Beban
    add_btn = ft.Container(
        content=ft.Row(
            [
                ft.Icon(ft.Icons.ADD_ROUNDED, size=16, color=ORANGE_PRIMARY),
                ft.Text(
                    "Tambah Beban",
                    size=12,
                    weight=ft.FontWeight.W_600,
                    color=ORANGE_PRIMARY,
                ),
            ],
            spacing=6,
            alignment=ft.MainAxisAlignment.CENTER,
        ),
        bgcolor=SURFACE_WHITE,
        border=ft.Border.all(1, BORDER_SUBTLE),
        border_radius=16,
        padding=ft.Padding(14, 8, 14, 8),
        ink=True,
        on_click=tambah_beban,
    )

    # Tombol Hitung Sizing 
    calc_btn = ft.Container(
        content=ft.Row(
            [
                ft.Icon(ft.Icons.BOLT_ROUNDED, size=18, color=SURFACE_WHITE),
                ft.Text(
                    "Hitung Sizing PLTS",
                    size=14,
                    weight=ft.FontWeight.BOLD,
                    color=SURFACE_WHITE,
                ),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=8,
        ),
        bgcolor=ORANGE_PRIMARY,
        border_radius=25,
        padding=ft.Padding(26, 11, 26, 11),
        shadow=ft.BoxShadow(
            spread_radius=0,
            blur_radius=12,
            color="black,0.12",
            offset=ft.Offset(0, 3),
        ),
        ink=True,
        on_click=hitung_sizing,
    )

    reset_btn = ft.Container(
        content=ft.Row(
            [ft.Icon(ft.Icons.REFRESH_ROUNDED, size=18, color=TEXT_DARK), ft.Text("Reset", size=14, weight=ft.FontWeight.BOLD, color=TEXT_DARK)],
            alignment=ft.MainAxisAlignment.CENTER, spacing=8,
        ),
        bgcolor=SURFACE_WHITE,
        border=ft.Border.all(1, BORDER_SUBTLE),
        border_radius=25,
        padding=ft.Padding(26, 11, 26, 11),
        shadow=ft.BoxShadow(spread_radius=0, blur_radius=12, color="black,0.08", offset=ft.Offset(0, 3)),
        ink=True,
        on_click=reset_form,
    )

    # 1. HEADER
    header_top = ft.Container(
        bgcolor=SURFACE_WHITE,
        border_radius=16,
        padding=ft.Padding(24, 14, 24, 14),
        border=ft.Border.all(1, BORDER_SUBTLE),
        shadow=ft.BoxShadow(
            spread_radius=0,
            blur_radius=8,
            color="black,0.02",
            offset=ft.Offset(0, 2),
        ),
        content=ft.Row(
            [
                # Logo
                ft.Row(
                    [
                        ft.Container(
                            width=34,
                            height=34,
                            border_radius=10,
                            bgcolor=ORANGE_PRIMARY,
                            alignment=ft.Alignment(0, 0),
                            content=ft.Icon(
                                ft.Icons.WB_SUNNY_ROUNDED,
                                size=20,
                                color=SURFACE_WHITE,
                            ),
                        ),
                        ft.Text(
                            "SUNFLOW PV",
                            size=18,
                            weight=ft.FontWeight.W_800,
                            color=TEXT_DARK,
                        ),
                    ],
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                # Judul Aplikasi
                ft.Text(
                    "Solar PV Sizing",
                    size=15,
                    weight=ft.FontWeight.BOLD,
                    color=TEXT_DARK,
                ),
                # Tombol Info
                ft.Container(
                    bgcolor=ORANGE_SOFT,
                    border_radius=20,
                    padding=ft.Padding(12, 6, 12, 6),
                    ink=True,
                    on_click=lambda e: open_docs(page),
                    content=ft.Row(
                        [
                            ft.Icon(ft.Icons.MENU_BOOK_ROUNDED, size=14, color=ORANGE_PRIMARY),
                            ft.Text(
                                "Info",
                                size=11,
                                weight=ft.FontWeight.W_600,
                                color=ORANGE_PRIMARY,
                            ),
                        ],
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )

    # 2. LAYOUT TENGAH
    param_card = ft.Container(
        bgcolor=SURFACE_WHITE,
        border_radius=14,
        padding=ft.Padding(16, 14, 16, 14),
        border=ft.Border.all(1, BORDER_SUBTLE),
        shadow=ft.BoxShadow(
            spread_radius=0,
            blur_radius=8,
            color="black,0.03",
            offset=ft.Offset(0, 2),
        ),
        content=ft.Row(
            [
                ft.Column(
                    [psh, panel_power, dod, batt_eff],
                    spacing=8,
                    expand=True,
                ),
                ft.Column(
                    [derating, autonomy, inverter_margin, info_tip],
                    spacing=8,
                    expand=True,
                ),
            ],
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.START,
        ),
    )

    # Container input
    left_input_cards = ft.Container(
        width=560,
        content=ft.Column(
            [
                section_header(
                    "1",
                    "Profil Beban Listrik",
                    "Daftar peralatan elektronik dan durasi pemakaian per hari",
                ),
                kolom_beban,
                ft.Row([add_btn], alignment=ft.MainAxisAlignment.START),
                ft.Container(height=4),

                section_header(
                    "2",
                    "Parameter Sistem PLTS",
                    "Spesifikasi modul surya. Lihat rincian parameter input pada opsi info",
                ),
                param_card,
                ft.Container(height=4),

                ft.Row([calc_btn, reset_btn], alignment=ft.MainAxisAlignment.START, spacing=10),
                banner_error,
            ],
            spacing=6,
        ),
    )

    # Teks hero
    right_text_section = ft.Container(
        expand=True,
        padding=ft.Padding(20, 10, 16, 16),
        content=ft.Column(
            [
                ft.Column(
                    [
                        ft.Text(
                            size=28,
                            weight=ft.FontWeight.W_800,
                            color=TEXT_DARK,
                            no_wrap=False,
                            spans=[
                                ft.TextSpan(
                                    "Here's Your ",
                                    style=ft.TextStyle(color=TEXT_DARK),
                                ),
                                ft.TextSpan(
                                    "Solar PV Planner",
                                    style=ft.TextStyle(color=ORANGE_PRIMARY),
                                ),
                            ],
                        ),
                        ft.Text(
                            "Simulasikan dan rancang kebutuhan pembangkit listrik tenaga surya secara mandiri dan optimal.",
                            size=13,
                            color=TEXT_DARK,
                            no_wrap=False,
                        ),
                    ],
                    spacing=4,
                ),
                
            ],
            spacing=10,
        ),
    )

    # Background gambar panel surya: DecorationImage cover mengikuti ukuran container (autofit window)
    middle_section = ft.Container(
        image=ft.DecorationImage(src="/solar_house.jpg", fit=ft.BoxFit.COVER),
        border_radius=20,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        padding=ft.Padding(0, 14, 24, 14),
        content=ft.Row(
            [
                left_input_cards,
                right_text_section,
            ],
            spacing=20,
            vertical_alignment=ft.CrossAxisAlignment.START,
        ),
    )

    # 3. LAYOUT BAWAH
    bottom_section = ft.Column(
        [
            section_header(
                "3",
                "Hasil Analisis & Rekomendasi Sizing",
                "Estimasi kapasitas komponen utama sistem PLTS",
            ),
            kolom_hasil,
        ],
        spacing=8,
    )

    # 4. PAGE LAYOUT
    page_layout = ft.Container(
        padding=ft.Padding(32, 20, 32, 36),
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                # 1. Header
                header_top,
                ft.Container(height=4),

                # 2. Tengah
                middle_section,
                ft.Container(height=12),

                # 3. Bawah
                bottom_section,
            ],
            spacing=12,
        ),
    )

    page.add(page_layout)
