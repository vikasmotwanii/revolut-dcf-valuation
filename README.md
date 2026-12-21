# Revolut Group | Equity Valuation

An independent financial modelling and valuation project combining **Excel and Python** to analyse Revolut Group Holdings Ltd. using its publicly reported FY2025 financial results.

**[Launch interactive dashboard](https://vikas-revolut-valuation.streamlit.app/)** · **[Download Excel model](Revolut_DCF_Valuation.xlsx)**

## Valuation snapshot

**Valuation date: 31 December 2025** · GBP

| Method | Base case |
| --- | ---: |
| FCFE discounted cash flow | £14.55bn |
| Exit P/E cross-check | £31.82bn |
| Cost of equity | 13.0% |
| Perpetual growth | 3.0% |

## Interactive valuation simulator

The Streamlit dashboard connects directly to the Excel model's historical data and base-case assumptions.

- Bear, base and bull scenario analysis
- Adjustable growth, profitability, capital and valuation assumptions
- Dynamic DCF sensitivity heatmap
- Five-year financial forecasts and equity cash flow projections
- Excel model and scenario CSV downloads

## Excel financial model

![Excel valuation dashboard](assets/valuation-dashboard.png)

## Methodology

Revolut's regulated financial services activities make free cash flow to equity (FCFE) an appropriate modelling approach. The model estimates distributable equity cash flow by deducting incremental regulatory capital retained for growth from net profit, and discounts expected cash flows at the cost of equity. An exit P/E multiple provides a valuation cross-check.

Historical data covers FY2024–2025; the forecast covers FY2026–2030. The Python base case reconciles with the Excel model, including all 25 sensitivity table values.

## Technology

| Tool | Purpose |
| --- | --- |
| Excel | Financial modelling, forecasts and DCF |
| Python | Valuation calculations and scenario modelling |
| Pandas & Altair | Data analysis and visualization |
| Streamlit | Interactive web dashboard |

### Run locally

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Tests: `python -m unittest discover -s tests -v`

## Sources and limitations

- [FY2025 Annual Report](https://assets.revolut.com/pdf/annualreport2025.pdf#page=96) and [Pillar 3 disclosures](https://assets.revolut.com/pdf/FY25_RGHL_Pillar_3_Report.pdf#page=5)
- [Revolut reports and results](https://www.revolut.com/reports-and-results/)
- [Damodaran: financial service company value drivers](https://pages.stern.nyu.edu/adamodar/New_Home_Page/littlebook/bankvaluedriver.htm)
- [2025 share sale](https://www.revolut.com/en-FR/news/revolut_completes_fundraising_process_establishing_75_billion_valuation/) and [2026 fundraising announcement](https://www.revolut.com/en-FR/news/revolut_completes_fundraising_process_establishing_115_billion_valuation/)
- [Revolut wordmark](https://commons.wikimedia.org/wiki/File:Revolut_logo.svg) (company identification only)

Valuation results are illustrative and sensitive to terminal assumptions (approximately 86% of base DCF equity value is terminal value). Regulatory capital reinvestment is simplified; liquidity, entity-level capital constraints and release of excess CET1 are not modelled. Announced USD private financing valuations are context only, not directly comparable to the retrospective GBP DCF.

## Author

**Vikas Motwani** | Finance Student, NEOMA Business School

*Independent portfolio project. Not affiliated with Revolut. Illustrative valuations, not investment recommendations.*
