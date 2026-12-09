import flet as ft

from src.ui.components import ORANGE_PRIMARY, TEXT_DARK


def _param(nama: str, keterangan: str) -> ft.Text:
    return ft.Text(f"• {nama}: {keterangan}", size=12, color=TEXT_DARK)


def open_docs(page: ft.Page):
    """Tampilkan dialog dokumentasi parameter input."""
    docs_dialog = ft.AlertDialog(
        modal=True,
        bgcolor="#ECEAE5",
        title=ft.Text("Dokumentasi Parameter Input", weight=ft.FontWeight.BOLD, color=ORANGE_PRIMARY),
        content=ft.Container(
            width=520,
            content=ft.Column(
                [
                    ft.Text("Profil Beban Listrik", weight=ft.FontWeight.BOLD, size=13, color=ORANGE_PRIMARY),
                    _param("Nama Perangkat", "nama alat elektronik, wajib diisi."),
                    _param("Daya", "daya terukur perangkat dalam Watt (W), harus > 0."),
                    _param("Qty", "jumlah unit perangkat, harus > 0."),
                    _param("Durasi", "lama pemakaian per hari dalam jam, > 0 dan <= 24."),
                    ft.Container(height=6),
                    ft.Text("Parameter Sistem PLTS", weight=ft.FontWeight.BOLD, size=13, color=ORANGE_PRIMARY),
                    _param("PSH (Insolasi)", "jam puncak sinar matahari, rata-rata Indonesia 4.0–5.5 jam/hari, harus > 0."),
                    _param("Derating Factor", "faktor rugi-rugi sistem, biasanya 0.7–0.9, rentang 0 < x <= 1."),
                    _param("Kapasitas Panel", "daya satu modul surya dalam Wp, harus > 0."),
                    _param("Cadangan Otonomi", "hari cadangan operasi baterai saat tidak ada matahari, tidak boleh negatif."),
                    _param("DoD Baterai", "kedalaman pengosongan baterai, rentang 0 < x <= 1 (misal 0.8)."),
                    _param("Efisiensi Baterai", "efisiensi pengisian/pengosongan, rentang 0 < x <= 1 (misal 0.9)."),
                    _param("Margin Inverter", "faktor keamanan kapasitas inverter, harus >= 1 (misal 1.25)."),
                ],
                spacing=4,
                tight=True,
                scroll=ft.ScrollMode.AUTO,
            ),
        ),
        actions=[
            ft.TextButton(
                "Tutup",
                style=ft.ButtonStyle(color=ORANGE_PRIMARY),
                on_click=lambda e: (
                    setattr(docs_dialog, "open", False),
                    page.update(),
                ),
            ),
        ],
        actions_alignment=ft.MainAxisAlignment.END,
    )
    page.overlay.append(docs_dialog)
    docs_dialog.open = True
    page.update()
