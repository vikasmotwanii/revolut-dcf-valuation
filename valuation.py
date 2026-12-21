"""Reproduce the published Revolut Excel model using readable Python functions.

Amounts are in GBP millions. Forecasts are illustrative analyst assumptions,
not management guidance or an investment recommendation.
"""

from pathlib import Path
from openpyxl import load_workbook

WORKBOOK = Path(__file__).with_name("Revolut_DCF_Valuation.xlsx")
YEARS = range(2026, 2031)

# Presets are transparent research scenarios, not probability estimates.
# Shifts are percentage-point changes to the Excel forecast assumptions.
SCENARIOS = {
    "Bear": {"growth_shift": -0.05, "margin_shift": -0.04, "rwa_shift": 0.00,
             "cost_equity": 0.15, "terminal_growth": 0.02, "capital_ratio": 0.45,
             "exit_pe": 15.0},
    "Base": {"growth_shift": 0.0, "margin_shift": 0.0, "rwa_shift": 0.0},
    "Bull": {"growth_shift": 0.05, "margin_shift": 0.03, "rwa_shift": 0.03,
             "cost_equity": 0.11, "terminal_growth": 0.035, "capital_ratio": 0.35,
             "exit_pe": 25.0},
}


def load_inputs(path=WORKBOOK):
    """Read historical actuals and base assumptions from the Excel file."""
    workbook = load_workbook(path, data_only=True, read_only=True)
    actuals, assumptions = workbook["Actuals"], workbook["Assumptions"]
    actual_rows = {
        "fee_income": 8, "interest_income": 9, "other_income": 10,
        "revenue": 11, "profit_before_tax": 12, "tax_expense": 13,
        "net_profit": 14, "book_equity": 16, "total_assets": 17,
        "customer_liabilities": 18, "rwa": 20, "cet1_capital": 21,
    }
    historical = []
    for year, column in [(2024, 3), (2025, 4)]:
        row = {name: float(actuals.cell(number, column).value)
               for name, number in actual_rows.items()}
        row.update(year=year, pbt_margin=row["profit_before_tax"] / row["revenue"],
                   cet1_ratio=row["cet1_capital"] / row["rwa"])
        historical.append(row)

    driver_rows = {"fee_growth": 8, "interest_growth": 9, "other_growth": 10,
                   "pbt_margin": 11, "tax_rate": 12, "rwa_growth": 13}
    drivers = {
        key: [float(assumptions.cell(row, col).value) for col in range(5, 10)]
        for key, row in driver_rows.items()
    }
    inputs = {
        "historical": historical, "drivers": drivers,
        "cost_equity": float(assumptions["C21"].value),
        "risk_free": float(assumptions["C18"].value),
        "equity_risk_premium": float(assumptions["C19"].value),
        "beta": float(assumptions["C20"].value),
        "capital_ratio": float(assumptions["C22"].value),
        "terminal_growth": float(assumptions["C23"].value),
        "terminal_margin": float(assumptions["C24"].value),
        "exit_pe": float(assumptions["C25"].value),
        "cost_step": float(assumptions["C26"].value),
        "growth_step": float(assumptions["C27"].value),
        "minimum_capital": float(actuals["D23"].value),
        "financing_2025": float(actuals["D31"].value),
        "financing_2026": float(actuals["D32"].value),
    }
    workbook.close()
    return inputs


def preset(inputs, scenario="Base"):
    """Overlay a scenario's illustrative changes on the workbook's base inputs."""
    settings = {key: inputs[key] for key in
                ("cost_equity", "terminal_growth", "capital_ratio", "exit_pe")}
    settings.update(SCENARIOS[scenario])
    return settings


def forecast(inputs, settings):
    """Build the forecast one year at a time; capital retention follows RWA growth."""
    starting = inputs["historical"][-1]
    drivers = inputs["drivers"]
    previous = starting.copy()
    rows = []
    for index, year in enumerate(YEARS):
        growth_adjustment = settings["growth_shift"]
        fee = previous["fee_income"] * (1 + drivers["fee_growth"][index] + growth_adjustment)
        interest = previous["interest_income"] * (1 + drivers["interest_growth"][index] + growth_adjustment)
        other = previous["other_income"] * (1 + drivers["other_growth"][index] + growth_adjustment)
        revenue = fee + interest + other
        margin = drivers["pbt_margin"][index] + settings["margin_shift"]
        pbt = revenue * margin
        tax_rate = drivers["tax_rate"][index]
        tax = pbt * tax_rate
        net_profit = pbt - tax

        rwa_growth = drivers["rwa_growth"][index] + settings["rwa_shift"]
        rwa = previous["rwa"] * (1 + rwa_growth)
        reinvestment = max(0, rwa - previous["rwa"]) * settings["capital_ratio"]
        cet1 = previous["cet1_capital"] + reinvestment
        fcfe = net_profit - reinvestment
        discount_factor = 1 / (1 + settings["cost_equity"]) ** (index + 1)

        row = {
            "year": year, "fee_income": fee, "interest_income": interest,
            "other_income": other, "revenue": revenue,
            "revenue_growth": revenue / previous["revenue"] - 1,
            "pbt_margin": margin, "profit_before_tax": pbt,
            "tax_rate": tax_rate, "tax_expense": tax, "net_profit": net_profit,
            "rwa_growth": rwa_growth, "rwa": rwa, "reinvestment": reinvestment,
            "cet1_capital": cet1, "cet1_ratio": cet1 / rwa,
            "fcfe": fcfe, "discount_factor": discount_factor,
            "pv_fcfe": fcfe * discount_factor,
        }
        rows.append(row)
        previous = row
    return rows


def calculate_value(inputs, settings):
    """Calculate FCFE equity DCF and P/E cross-check using year-end discounting."""
    k, g = settings["cost_equity"], settings["terminal_growth"]
    if k <= g or k <= 0 or g < 0:
        raise ValueError("Cost of equity must exceed non-negative perpetual growth.")
    if not inputs["minimum_capital"] <= settings["capital_ratio"] <= 1:
        raise ValueError("Capital retention assumption is outside the model's permitted range.")
    if settings["exit_pe"] <= 0:
        raise ValueError("The exit P/E must be positive.")
    term_margin = inputs["terminal_margin"] + settings["margin_shift"]
    if not 0 <= term_margin <= 1:
        raise ValueError("Terminal margin must be between zero and one.")

    rows = forecast(inputs, settings)
    last = rows[-1]
    pv_forecast = sum(row["pv_fcfe"] for row in rows)
    # Forecast 2031 explicitly rather than growing 2030 FCFE mechanically.
    terminal_revenue = last["revenue"] * (1 + g)
    terminal_net_profit = terminal_revenue * term_margin * (1 - last["tax_rate"])
    terminal_reinvestment = max(0, last["rwa"] * g) * settings["capital_ratio"]
    terminal_fcfe = terminal_net_profit - terminal_reinvestment
    terminal_value = terminal_fcfe / (k - g)
    discount_factor = last["discount_factor"]
    pv_terminal = terminal_value * discount_factor
    equity_dcf = pv_forecast + pv_terminal
    pv_exit = last["net_profit"] * settings["exit_pe"] * discount_factor
    return {
        "forecast": rows, "pv_forecast": pv_forecast, "terminal_fcfe": terminal_fcfe,
        "terminal_net_profit": terminal_net_profit, "terminal_reinvestment": terminal_reinvestment,
        "terminal_value": terminal_value, "pv_terminal": pv_terminal,
        "equity_dcf": equity_dcf, "pv_exit": pv_exit, "equity_exit": pv_forecast + pv_exit,
        "terminal_share": pv_terminal / equity_dcf if equity_dcf > 0 else None,
        "terminal_margin": term_margin,
    }


def sensitivity(inputs, settings):
    """Excel-style two-way sensitivity, centred on the selected cost and growth."""
    result = []
    for k_delta in range(-2, 3):
        for g_delta in range(-2, 3):
            k = round(settings["cost_equity"] + k_delta * inputs["cost_step"], 8)
            g = round(settings["terminal_growth"] + g_delta * inputs["growth_step"], 8)
            changed = dict(settings, cost_equity=k, terminal_growth=g)
            value = None
            if k > g >= 0:
                value = calculate_value(inputs, changed)["equity_dcf"]
            result.append({"cost_equity": k, "terminal_growth": g, "equity_value": value,
                           "center": k_delta == 0 and g_delta == 0})
    return result
