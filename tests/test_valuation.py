"""Tests for valuation calculations."""

import unittest

from utils.valuation import calculate_capm, calculate_dcf, calculate_intrinsic_value, calculate_wacc, dcf_sensitivity_analysis


class ValuationTests(unittest.TestCase):
    def test_capm_and_wacc(self) -> None:
        self.assertAlmostEqual(calculate_capm(0.04, 1.2, 0.09), 0.10)
        self.assertAlmostEqual(calculate_wacc(0.10, 0.05, 800, 200, 0.25), 0.0875)

    def test_dcf_and_intrinsic_value(self) -> None:
        valuation = calculate_dcf(100, 0.05, 0.10, 0.03)
        self.assertGreater(valuation["enterprise_value"], 0)
        self.assertEqual(calculate_intrinsic_value(1000, 100), 10)

    def test_dcf_rejects_invalid_terminal_assumption(self) -> None:
        with self.assertRaises(ValueError):
            calculate_dcf(100, 0.05, 0.03, 0.03)
        self.assertEqual(len(dcf_sensitivity_analysis(100, 0.05, [0.1], [0.02, 0.03])), 2)
