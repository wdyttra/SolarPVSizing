from pathlib import Path
import flet as ft
from src.ui.app import main

ASSETS_DIR = Path(__file__).resolve().parent / "assets"

if __name__ == "__main__":
    ft.run(main, assets_dir=str(ASSETS_DIR))
