import unittest
from src.logic.pv_sizing import calculate_panel_count, calculate_pv_required_wp


class TestPVSizing(unittest.TestCase):
    def test_pv_required(self):
        self.assertAlmostEqual(calculate_pv_required_wp(3000, 5, 0.8), 750)

    def test_panel_count(self):
        self.assertEqual(calculate_panel_count(750, 450), 2)
