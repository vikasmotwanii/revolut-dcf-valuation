# Revolut Group | Equity Valuation

An independent financial modelling project valuing Revolut Group Holdings Ltd. as at 31 December 2025, using the FY2025 financial statements released in March 2026.

**[Launch the live valuation simulator](https://vikas-revolut-valuation.streamlit.app/)**

**[Download the Excel valuation model](Revolut_DCF_Valuation.xlsx)** · **[Streamlit simulator source](app.py)**

![Revolut equity valuation dashboard](assets/valuation-dashboard.png)

## Valuation summary

| Method / assumption | Base case |
| --- | ---: |
| FCFE discounted cash flow (perpetuity growth) | £14.55bn |
| Exit P/E cross-check | £31.82bn |
| Cost of equity | 13.0% |
| Perpetual growth rate | 3.0% |
| Exit P/E (illustrative) | 20.0× |

## Interactive Streamlit simulator

The web dashboard reproduces the Excel base case using the workbook's own published actuals and forecast drivers. It includes a two-way DCF sensitivity heatmap, editable operating and equity valuation assumptions, fixed bear/base/bull presets, and a five-year forecast with downloadable CSV. Web controls never overwrite the original workbook.

### Run locally

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

### Deploy

In [Streamlit Community Cloud](https://share.streamlit.io/), create an app from `vikasmotwanii/revolut-dcf-valuation`, branch `main`, entry point `app.py`.

### Illustrative presets

| Assumption | Bear | Base | Bull |
| --- | ---: | ---: | ---: |
| Annual fee, interest and other income growth shift | −5 pp | 0 pp | +5 pp |
| Forecast and terminal pre-tax margin shift | −4 pp | 0 pp | +3 pp |
| Annual RWA growth shift | 0 pp | 0 pp | +3 pp |
| Cost of equity | 15% | 13% | 11% |
| Perpetual growth | 2% | 3% | 3.5% |
| Incremental CET1 / RWA growth | 45% | 40% | 35% |
| Exit P/E | 15× | 20× | 25× |

These are independently chosen hypothetical scenarios, not probability-weighted estimates or management guidance.

### Python files

- `valuation.py`: reads the original Excel inputs and reproduces the FCFE forecast, DCF, exit P/E and sensitivity calculations.
- `app.py`: Streamlit interface and Altair charts.
- `tests/`: automated reconciliation against the workbook, including all 25 sensitivity cells and the scenario controls.

Run tests with `python -m unittest discover -s tests -v`.

## Model structure

| Worksheet | Purpose |
| --- | --- |
| Cover | Scope, valuation date and navigation |
| Summary | Financial performance and valuation dashboard |
| Valuation | Discounted cash flow, exit multiple, sensitivity and model checks |
| Assumptions | Editable revenue growth, margins, regulatory capital and valuation inputs |
| Forecast | Five-year income and equity cash flow projections (2026–2030) |
| Actuals | Reported 2024–2025 financials and source reconciliation |

## Methodology

Revolut combines fintech services with regulated banking operations. The valuation therefore discounts estimated free cash flow to equity (FCFE), rather than enterprise-level free cash flow. Distributable cash flow is approximated as net profit less incremental regulatory capital retained to support growth.

The model forecasts fee, interest and other income, profit margins, tax and risk-weighted exposures. The base case uses illustrative CAPM inputs and a 40% incremental CET1-to-RWA growth assumption. A two-way sensitivity table tests the cost of equity and perpetual growth rate.

## Interpretation and limitations

- The perpetuity valuation assigns approximately 86% of equity value to the terminal value; assumptions matter substantially.
- The capital forecast is simplified and does not model liquidity or entity-level capital requirements, or release existing excess CET1 capital.
- The discount rate and exit multiple are analyst assumptions, not market-calibrated estimates or management guidance.
- Revolut's announced private financing valuations of US$75bn (November 2025) and US$115bn (November 2026) are context only. They are at different dates and in a different currency from the retrospective GBP valuation.

## How to use

Download the workbook, open it in desktop Microsoft Excel, review the historical figures and adjust the highlighted input cells in **Assumptions**. Recalculate the model (F9) after changing inputs, and review the valuation checks and sensitivity table.

## Sources

- [Revolut reports and results](https://www.revolut.com/reports-and-results/)
- [FY2025 Annual Report, pp. 96–97](https://assets.revolut.com/pdf/annualreport2025.pdf#page=96)
- [FY2025 Pillar 3 disclosures, pp. 5–6](https://assets.revolut.com/pdf/FY25_RGHL_Pillar_3_Report.pdf#page=5)
- [Revolut: November 2025 financing announcement](https://www.revolut.com/en-FR/news/revolut_completes_fundraising_process_establishing_75_billion_valuation/)
- [Revolut: November 2026 financing announcement](https://www.revolut.com/en-FR/news/revolut_completes_fundraising_process_establishing_115_billion_valuation/)
- [Aswath Damodaran: financial service company value drivers](https://pages.stern.nyu.edu/adamodar/New_Home_Page/littlebook/bankvaluedriver.htm)
- [Revolut wordmark source (Wikimedia Commons)](https://commons.wikimedia.org/wiki/File:Revolut_logo.svg), used for company identification only. Revolut's mark belongs to Revolut.

## Author

**Vikas Motwani** | Finance student, NEOMA Business School

Microsoft Excel · Financial modelling · Corporate finance · Equity valuation

*Independent academic portfolio project. Not affiliated with Revolut. Illustrative valuation, not a quoted share price or investment recommendation.*
