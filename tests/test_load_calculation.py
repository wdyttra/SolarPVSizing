import unittest
from src.logic.load_calculation import calculate_daily_energy_wh
from src.models import LoadItem


class TestLoadCalculation(unittest.TestCase):
    def test_single_load(self):
        item = LoadItem("Lamp", 100, 2, 5)
        self.assertEqual(calculate_daily_energy_wh([item]), 1000)
