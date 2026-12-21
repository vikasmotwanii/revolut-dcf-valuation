"""Regression tests against the published Excel model."""
import unittest
from openpyxl import load_workbook
from valuation import WORKBOOK, load_inputs, preset, calculate_value, sensitivity


class TestValuation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = load_inputs()
        cls.base = preset(cls.inputs)
        cls.workbook = load_workbook(WORKBOOK, read_only=True, data_only=True)

    @classmethod
    def tearDownClass(cls):
        cls.workbook.close()

    def test_base_matches_excel_value(self):
        result = calculate_value(self.inputs, self.base)
        sheet = self.workbook["Valuation"]
        for key, cell in {"equity_dcf": "C24", "equity_exit": "C31",
                          "terminal_fcfe": "C20", "pv_terminal": "C23",
                          "pv_forecast": "C11", "terminal_share": "C25"}.items():
            self.assertAlmostEqual(result[key], sheet[cell].value, places=7)

    def test_every_forecast_year_matches_excel(self):
        result = calculate_value(self.inputs, self.base)
        sheet = self.workbook["Forecast"]
        row_map = {"revenue": 14, "profit_before_tax": 17, "net_profit": 20,
                   "rwa": 22, "reinvestment": 25, "cet1_capital": 27,
                   "cet1_ratio": 28, "fcfe": 29, "pv_fcfe": 35}
        for column, forecast_row in enumerate(result["forecast"], start=5):
            for key, row in row_map.items():
                self.assertAlmostEqual(forecast_row[key], sheet.cell(row, column).value, places=7)

    def test_sensitivity_matches_all_25_excel_results(self):
        values = sensitivity(self.inputs, self.base)
        sheet = self.workbook["Valuation"]
        for index, cell in enumerate(values):
            excel_cell = sheet.cell(12 + index // 5, 6 + index % 5).value
            self.assertAlmostEqual(cell["equity_value"], excel_cell, places=7)
        self.assertTrue(values[12]["center"])

    def test_scenarios_are_ordered(self):
        values = [calculate_value(self.inputs, preset(self.inputs, name))["equity_dcf"]
                  for name in ["Bear", "Base", "Bull"]]
        self.assertLess(values[0], values[1])
        self.assertLess(values[1], values[2])

    def test_discount_rate_must_exceed_growth(self):
        with self.assertRaises(ValueError):
            calculate_value(self.inputs, dict(self.base, cost_equity=0.03, terminal_growth=0.03))

    def test_sensitivity_handles_invalid_edges(self):
        grid = sensitivity(self.inputs, dict(self.base, cost_equity=0.07, terminal_growth=0.05))
        self.assertTrue(any(cell["equity_value"] is None for cell in grid))
        self.assertIsNotNone(grid[12]["equity_value"])


if __name__ == "__main__":
    unittest.main()
