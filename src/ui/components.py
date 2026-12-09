import flet as ft


BG_PAGE = "#ECEAE5"
SURFACE_WHITE = "#FFFFFF"
SURFACE_INPUT = "#F8F9FA"
BORDER_SUBTLE = "#E5E3DC"

ORANGE_PRIMARY = "#FF5500"
ORANGE_SOFT = "#FFF0E6"

TEXT_DARK = "#18181B"
TEXT_MUTED = "#71717A"
TEXT_LIGHT = "#A1A1AA"

RED_ERROR = "#EF4444"


def section_header(number: str, title: str, subtitle: str = "") -> ft.Container:

    return ft.Container(
        bgcolor=SURFACE_WHITE,
        border_radius=14,
        border=ft.Border.all(1, BORDER_SUBTLE),
        shadow=ft.BoxShadow(
            spread_radius=0,
            blur_radius=8,
            color="black,0.03",
            offset=ft.Offset(0, 2),
        ),
        padding=ft.Padding(14, 12, 14, 12),
        content=ft.Row(
            [
                ft.Container(
                    width=30,
                    height=30,
                    border_radius=10,
                    bgcolor=ORANGE_PRIMARY,
                    alignment=ft.Alignment(0, 0),
                    shadow=ft.BoxShadow(
                        spread_radius=0,
                        blur_radius=8,
                        color="black,0.12",
                        offset=ft.Offset(0, 2),
                    ),
                    content=ft.Text(
                        number,
                        size=13,
                        weight=ft.FontWeight.BOLD,
                        color=SURFACE_WHITE,
                    ),
                ),
                ft.Column(
                    [
                        ft.Text(
                            title,
                            size=16,
                            weight=ft.FontWeight.BOLD,
                            color=TEXT_DARK,
                        ),
                        *(
                            [ft.Text(subtitle, size=12, color=TEXT_MUTED)]
                            if subtitle
                            else []
                        ),
                    ],
                    spacing=1,
                ),
            ],
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )


def styled_field(
    label: str,
    width: int = 0,
    value: str = "",
    suffix: str = "",
    expand: bool = False,
    hint_text: str = "",
) -> ft.TextField:

    return ft.TextField(
        label=label,
        value=value,
        hint_text=hint_text if hint_text else None,
        suffix=ft.Text(suffix, size=12, color=TEXT_MUTED, weight=ft.FontWeight.W_500)
        if suffix
        else None,
        width=width if width else None,
        expand=expand,
        bgcolor=SURFACE_INPUT,
        border_color=BORDER_SUBTLE,
        focused_border_color=ORANGE_PRIMARY,
        focused_border_width=2,
        cursor_color=ORANGE_PRIMARY,
        color=TEXT_DARK,
        label_style=ft.TextStyle(color=TEXT_MUTED, size=12, weight=ft.FontWeight.W_500),
        hint_style=ft.TextStyle(color=TEXT_LIGHT, size=12),
        text_size=13,
        content_padding=ft.Padding(12, 10, 12, 10),
        border_radius=10,
    )
