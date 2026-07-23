"""Tests for financial calculation tools."""

import unittest

from tools.financial_metrics import calculate_cagr


class CalculateCagrTests(unittest.TestCase):
    def test_calculates_percentage_and_rounds_to_two_decimals(self) -> None:
        self.assertEqual(calculate_cagr(100.0, 121.0, 2), 10.0)

    def test_rejects_invalid_inputs(self) -> None:
        for arguments in ((0.0, 100.0, 1), (100.0, 0.0, 1), (100.0, 110.0, 0)):
            with self.subTest(arguments=arguments):
                with self.assertRaises(ValueError):
                    calculate_cagr(*arguments)
