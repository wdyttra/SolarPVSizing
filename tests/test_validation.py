import unittest
from src.logic.validation import validate_system
from src.models import SystemParameters


class TestValidation(unittest.TestCase):
    def test_invalid_derating(self):
        params = SystemParameters(5, 1.5, 450, 1, 0.8, 0.9, 1.25)
        self.assertTrue(validate_system(params))
