"""Revolut equity valuation dashboard — an independent portfolio project."""
import altair as alt
import pandas as pd
import streamlit as st

from valuation import WORKBOOK, load_inputs, preset, calculate_value, sensitivity

st.set_page_config(page_title="Revolut | Equity Valuation", page_icon="📊", layout="wide")
BLUE = "#2357F3"
INK = "#131923"
MUTED = "#586579"
GRID = "#E6EBF1"
LOGO = "https://upload.wikimedia.org/wikipedia/commons/thumb/7/73/Revolut_logo.svg/330px-Revolut_logo.svg.png"

# Only basic styling and a company logo are HTML/CSS; all analysis is Python.
st.markdown(
    """
    <style>
    .block-container {max-width: 1440px; padding-top: 2rem; padding-bottom: 3rem;}
    .hero {display:flex; align-items:center; justify-content:space-between; gap:20px;
        flex-wrap:wrap; padding:24px 28px; background:#141820; color:#FFFFFF;
        border-radius:14px; border-bottom:4px solid #2357F3;}
    .hero-brand {display:flex; align-items:center; gap:23px; flex-wrap:wrap;}
    .logo-tile {background:white; border-radius:8px; padding:15px 16px; display:flex;
        align-items:center; justify-content:center; width:150px; height:56px;}
    .logo-tile img {width:118px; height:auto; color:#131923; font-weight:700;}
    .hero h1 {color:#FFFFFF; font-size:29px; line-height:1.15; padding:0; margin:0;}
    .hero p {color:#D0D6E1; font-size:13px; margin:6px 0 0;}
    .hero-date {text-align:right; font-size:12px; color:#D0D6E1; line-height:1.65;}
    .hero-date strong {font-size:14px; color:white;}
    [data-testid="stMetric"] {background:white; border:1px solid #DDE3EA;
        border-radius:12px; padding:16px !important; min-height:108px;}
    [data-testid="stMetricLabel"] {color:#586579; font-weight:600;}
    [data-testid="stMetricValue"] {font-size:clamp(23px,2.4vw,36px); font-weight:750;}
    .st-key-metric_dcf [data-testid="stMetric"] {border-left:4px solid #2357F3;}
    [class*="st-key-panel_"] {background:white; border-radius:12px;}
    [class*="st-key-panel_"] h3 {font-size:18px; padding:0;}
    [data-testid="stCaptionContainer"] p {color:#586579 !important;}
    [data-testid="stTabs"] button[role="tab"] {font-weight:600; padding-left:16px; padding-right:16px;}
    @media (max-width:640px) {.block-container {padding-top:1rem;} .hero {padding:20px;}
        .hero h1 {font-size:24px;} .hero-date {text-align:left;}}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def cached_inputs():
    return load_inputs()


def bn(value):
    """Format GBP millions as billions."""
    return f"£{value / 1000:,.2f}bn"


def chart_style(chart):
    return (
        chart.configure(background="#FFFFFF")
        .configure_view(stroke=None)
        .configure_axis(
            labelColor=MUTED, titleColor=MUTED, gridColor=GRID, domain=False,
            tickSize=0, labelPadding=6, titlePadding=10, labelFontSize=11, titleFontSize=11,
        )
        .configure_legend(
            orient="bottom", title=None, labelColor=INK, symbolOpacity=1,
            labelFontSize=11, symbolSize=95,
        )
    )


def comparison_chart(result):
    table = pd.DataFrame([
        {"Method": method, "Component": component, "Value (£bn)": value / 1000,
         "Order": order}
        for method, terminal in [("FCFE perpetuity", result["pv_terminal"]), ("Exit P/E", result["pv_exit"])]
        for component, value, order in [("Forecast FCFE", result["pv_forecast"], 0), ("Terminal equity", terminal, 1)]
    ])
    base = alt.Chart(table).mark_bar(cornerRadiusEnd=4, size=34).encode(
        y=alt.Y("Method:N", title=None, sort=["FCFE perpetuity", "Exit P/E"]),
        x=alt.X("Value (£bn):Q", title="Present value (£bn)", stack="zero"),
        color=alt.Color("Component:N", scale=alt.Scale(domain=["Forecast FCFE", "Terminal equity"], range=["#97ADFF", BLUE])),
        order="Order:Q",
        tooltip=["Method:N", "Component:N", alt.Tooltip("Value (£bn):Q", format=".2f")],
    )
    return chart_style(base.properties(height=145))


def heatmap(inputs, settings):
    data = pd.DataFrame(sensitivity(inputs, settings))
    data["Cost of equity"] = data["cost_equity"].map(lambda x: f"{x:.1%}")
    data["Perpetual growth"] = data["terminal_growth"].map(lambda x: f"{x:.1%}")
    data["Value (£bn)"] = data["equity_value"] / 1000
    data["Display"] = data["Value (£bn)"].map(lambda x: f"{x:.2f}" if pd.notna(x) else "N/A")
    valid = data["Value (£bn)"].dropna()
    middle = (valid.min() + valid.max()) / 2
    data["Dark label"] = data["Value (£bn)"].fillna(middle) <= middle
    x_order = data.sort_values("terminal_growth")["Perpetual growth"].unique().tolist()
    y_order = data.sort_values("cost_equity")["Cost of equity"].unique().tolist()
    base = alt.Chart(data).encode(
        x=alt.X("Perpetual growth:N", sort=x_order, axis=alt.Axis(orient="top", labelAngle=0), title="Perpetual growth"),
        y=alt.Y("Cost of equity:N", sort=y_order, title="Cost of equity"),
        tooltip=["Cost of equity:N", "Perpetual growth:N", alt.Tooltip("Value (£bn):Q", format=".2f")],
    )
    tiles = base.mark_rect(stroke="#FFFFFF", strokeWidth=2).encode(
        color=alt.condition(
            "isValid(datum['Value (£bn)'])",
            alt.Color("Value (£bn):Q", scale=alt.Scale(scheme="blues"), legend=None),
            alt.value("#E5E8EF"),
        )
    )
    labels = base.mark_text(fontSize=13, fontWeight=600).encode(
        text="Display:N",
        color=alt.condition("datum['Dark label']", alt.value(INK), alt.value("#FFFFFF")),
    )
    selected = base.transform_filter(alt.datum.center).mark_rect(fillOpacity=0, stroke=INK, strokeWidth=2.8)
    return chart_style((tiles + labels + selected).properties(height=240))


def forecast_chart(historical, forecast_rows):
    rows = historical + forecast_rows
    frame = pd.DataFrame(rows)
    frame["Period"] = frame["year"].map(lambda year: f"{year}{'A' if year <= 2025 else 'E'}")
    frame["Type"] = frame["year"].map(lambda year: "Actual" if year <= 2025 else "Forecast")
    frame["Revenue (£bn)"] = frame["revenue"] / 1000
    frame["Net profit (£bn)"] = frame["net_profit"] / 1000
    bars = alt.Chart(frame).mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        x=alt.X("Period:N", sort=frame["Period"].tolist(), axis=alt.Axis(labelAngle=0), title=None),
        y=alt.Y("Revenue (£bn):Q", title="£bn"),
        color=alt.Color("Type:N", scale=alt.Scale(domain=["Actual", "Forecast"], range=[INK, BLUE])),
        tooltip=["Period:N", alt.Tooltip("Revenue (£bn):Q", format=".2f"), alt.Tooltip("Net profit (£bn):Q", format=".2f")],
    )
    line = alt.Chart(frame).mark_line(color="#E09B3D", strokeWidth=2.5, point=True).encode(
        x=alt.X("Period:N", sort=frame["Period"].tolist(), title=None),
        y=alt.Y("Net profit (£bn):Q", title="£bn"),
        tooltip=["Period:N", alt.Tooltip("Net profit (£bn):Q", format=".2f")],
    )
    return chart_style((bars + line).properties(height=225))


def cashflow_chart(rows):
    frame = pd.DataFrame(rows)
    frame["Year"] = frame["year"].astype(str)
    frame["Net profit"] = frame["net_profit"] / 1000
    frame["Capital retained"] = frame["reinvestment"] / 1000
    frame["Free cash flow to equity"] = frame["fcfe"] / 1000
    long = frame.melt("Year", value_vars=["Net profit", "Capital retained", "Free cash flow to equity"],
                      var_name="Measure", value_name="Value (£bn)")
    chart = alt.Chart(long).mark_bar(cornerRadiusTopLeft=2, cornerRadiusTopRight=2).encode(
        x=alt.X("Year:N", title=None, axis=alt.Axis(labelAngle=0)),
        xOffset=alt.XOffset("Measure:N", sort=["Net profit", "Capital retained", "Free cash flow to equity"]),
        y=alt.Y("Value (£bn):Q", title="£bn"),
        color=alt.Color("Measure:N", scale=alt.Scale(
            domain=["Net profit", "Capital retained", "Free cash flow to equity"],
            range=[INK, "#A7B7D0", BLUE])),
        tooltip=["Year:N", "Measure:N", alt.Tooltip("Value (£bn):Q", format=".2f")],
    )
    return chart_style(chart.properties(height=225))


inputs = cached_inputs()
historical = inputs["historical"]
last_actual = historical[-1]
base_settings = preset(inputs, "Base")

with st.sidebar:
    st.header("Valuation assumptions", anchor=False)
    st.caption("Start with a scenario, then adjust the inputs to explore the model.")
    scenario = st.radio("Scenario", ["Bear", "Base", "Bull"], index=1, horizontal=True)
    defaults = preset(inputs, scenario)

    def percent_slider(label, field, low, high, step, help_text):
        """Show decimal model inputs as percentages or percentage-point shifts."""
        return st.slider(label, float(low), float(high), round(defaults[field] * 100, 2),
                         step=float(step), format="%.1f%%", key=f"{scenario}_{field}", help=help_text) / 100

    st.markdown("**Operating forecast**")
    settings = {
        "growth_shift": percent_slider("Revenue growth shift (pp)", "growth_shift", -12, 15, 0.5,
            "Added to each year's Excel fee, interest and other income growth assumptions."),
        "margin_shift": percent_slider("Pre-tax margin shift (pp)", "margin_shift", -15, 10, 0.5,
            "Added to each forecast year's pre-tax margin and the terminal margin."),
        "rwa_shift": percent_slider("RWA growth shift (pp)", "rwa_shift", -10, 10, 0.5,
            "Added to each year's Excel risk-weighted asset growth assumption."),
    }
    st.markdown("**Equity valuation**")
    settings.update({
        "cost_equity": percent_slider("Cost of equity", "cost_equity", 7, 22, 0.5,
            "Illustrative equity discount rate; base CAPM inputs are from the workbook."),
        "terminal_growth": percent_slider("Perpetual growth", "terminal_growth", 0, 5, 0.5,
            "Long-term growth of both revenue and RWA in the terminal cash flow."),
        "capital_ratio": percent_slider("Incremental CET1 / RWA growth", "capital_ratio", 23, 60, 1,
            "Fraction of incremental RWA retained as equity capital; distinct from the existing CET1 ratio."),
        "exit_pe": st.slider("Exit P/E multiple", 8.0, 35.0, float(defaults["exit_pe"]),
            step=0.5, format="%.1f×", key=f"{scenario}_exit_pe", help="Illustrative terminal equity earnings multiple."),
    })
    st.divider()
    st.download_button("Download original Excel model", WORKBOOK.read_bytes(),
        WORKBOOK.name, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        width="stretch", help="The original base case workbook. Current web assumptions do not modify this file.")
    st.caption("FY2025 data • retrospective valuation at 31 Dec 2025.")

result = calculate_value(inputs, settings)
base_result = calculate_value(inputs, base_settings)
rows = result["forecast"]
changed = any(abs(settings[key] - defaults[key]) > 1e-8 for key in settings)
active_label = scenario + (" · adjusted" if changed else " case")

st.markdown(
    f"""
    <div class="hero">
      <div class="hero-brand">
        <div class="logo-tile"><img src="{LOGO}" alt="Revolut" /></div>
        <div><h1>Equity valuation simulator</h1>
          <p>Revolut Group Holdings Ltd. &nbsp;·&nbsp; Independent project by Vikas Motwani</p></div>
      </div>
      <div class="hero-date">VALUATION DATE<br><strong>31 Dec 2025</strong><br>FY2025 actuals · GBP</div>
    </div>
    """, unsafe_allow_html=True
)
st.caption("Independent academic portfolio project. Not affiliated with Revolut. Illustrative valuations, not investment recommendations.")

dashboard, forecast_tab, methods = st.tabs(["Valuation dashboard", "Financial forecast", "Methodology & sources"])

with dashboard:
    st.subheader(f"{active_label} valuation", anchor=False)
    st.caption(f"Cost of equity {settings['cost_equity']:.1%}  ·  Perpetual growth {settings['terminal_growth']:.1%}  ·  Exit P/E {settings['exit_pe']:.1f}×")
    a, b, c, d = st.columns(4)
    with a:
        with st.container(key="metric_dcf"):
            st.metric("FCFE equity value", bn(result["equity_dcf"]), border=True, help="Present value of forecast and terminal equity cash flows.")
    b.metric("Exit P/E cross-check", bn(result["equity_exit"]), border=True)
    c.metric("2030E net profit", bn(rows[-1]["net_profit"]), border=True)
    share = result["terminal_share"]
    d.metric("Terminal value share", f"{share:.1%}" if share is not None else "N/A", border=True)

    left, right = st.columns([1.13, 1], gap="medium")
    with left:
        with st.container(border=True, key="panel_sensitivity"):
            st.markdown("### DCF sensitivity")
            st.caption("Implied equity value (£bn). Outline = selected assumptions.")
            st.altair_chart(heatmap(inputs, settings), width="stretch", theme=None)
            st.caption("N/A marks combinations where perpetual growth is invalid or equals/exceeds the discount rate.")
    with right:
        with st.container(border=True, key="panel_breakdown"):
            st.markdown("### Valuation breakdown")
            st.caption("Present value of forecast cash flow and terminal equity (£bn)")
            st.altair_chart(comparison_chart(result), width="stretch", theme=None)
            st.write(f"**PV of forecast FCFE:** {bn(result['pv_forecast'])}")
            st.write(f"**PV of perpetuity terminal value:** {bn(result['pv_terminal'])}")
            st.write(f"**PV of exit equity value:** {bn(result['pv_exit'])}")

    with st.container(border=True, key="panel_scenarios"):
        st.markdown("### Preset scenario comparison")
        st.caption("These are fixed illustrative scenarios. Sidebar changes affect the selected model, not the preset comparison.")
        scenarios = []
        for name in ["Bear", "Base", "Bull"]:
            assumptions = preset(inputs, name)
            output = calculate_value(inputs, assumptions)
            scenarios.append({
                "Scenario": name, "DCF equity (£bn)": output["equity_dcf"] / 1000,
                "Exit P/E equity (£bn)": output["equity_exit"] / 1000,
                "Cost of equity": assumptions["cost_equity"],
                "Perpetual growth": assumptions["terminal_growth"],
            })
        st.dataframe(pd.DataFrame(scenarios), hide_index=True, width="stretch",
            column_config={
                "DCF equity (£bn)": st.column_config.NumberColumn(format="%.2f"),
                "Exit P/E equity (£bn)": st.column_config.NumberColumn(format="%.2f"),
                "Cost of equity": st.column_config.NumberColumn(format="percent"),
                "Perpetual growth": st.column_config.NumberColumn(format="percent"),
            })
    if share is not None and share > 0.8:
        st.info("A large share of the DCF comes from terminal cash flows. Treat the results as highly sensitive to long-run assumptions.")
    if any(row["fcfe"] < 0 for row in rows):
        st.warning("Negative forecast FCFE represents an illustrative equity funding need, not distributable cash.")
    if result["equity_dcf"] < 0:
        st.warning("Negative implied equity value is a model output under these assumptions, not a quoted market valuation.")

with forecast_tab:
    st.subheader("Reported performance & forecasts", anchor=False)
    st.caption("FY2024–2025 actuals from public financial statements; FY2026–2030 analyst forecasts.")
    a, b, c, d = st.columns(4)
    a.metric("2025 revenue", bn(last_actual["revenue"]), delta=f"{last_actual['revenue'] / historical[0]['revenue'] - 1:.1%} YoY", border=True)
    b.metric("2025 net profit", bn(last_actual["net_profit"]), delta=f"{last_actual['net_profit'] / historical[0]['net_profit'] - 1:.1%} YoY", border=True)
    c.metric("2025 pre-tax margin", f"{last_actual['pbt_margin']:.1%}", border=True)
    d.metric("2025 CET1 ratio", f"{last_actual['cet1_ratio']:.1%}", border=True)
    left, right = st.columns(2, gap="medium")
    with left:
        with st.container(border=True, key="panel_revenue"):
            st.markdown("### Revenue and net profit")
            st.caption("Revenue bars • amber line = net profit • A = actual / E = estimate")
            st.altair_chart(forecast_chart(historical, rows), width="stretch", theme=None)
    with right:
        with st.container(border=True, key="panel_cashflow"):
            st.markdown("### Equity cash generation")
            st.caption("Net profit less capital retained for growth = FCFE")
            st.altair_chart(cashflow_chart(rows), width="stretch", theme=None)
    with st.container(border=True, key="panel_forecast"):
        st.markdown("### Five-year forecast")
        st.caption("GBP millions except percentages. Cash flows discounted at year-end.")
        columns = {"year": "Year", "revenue": "Revenue", "revenue_growth": "Growth",
            "pbt_margin": "PBT margin", "profit_before_tax": "PBT", "net_profit": "Net profit",
            "rwa": "RWA", "reinvestment": "Capital retained", "cet1_ratio": "CET1 ratio",
            "fcfe": "FCFE", "pv_fcfe": "PV of FCFE"}
        frame = pd.DataFrame(rows)[list(columns)].rename(columns=columns)
        configs = {name: st.column_config.NumberColumn(format="%.1f")
                   for name in ["Revenue", "PBT", "Net profit", "RWA", "Capital retained", "FCFE", "PV of FCFE"]}
        configs.update({name: st.column_config.NumberColumn(format="percent") for name in ["Growth", "PBT margin", "CET1 ratio"]})
        configs["Year"] = st.column_config.NumberColumn(format="%d")
        st.dataframe(frame, hide_index=True, width="stretch", column_config=configs)
        st.download_button("Download current forecast (CSV)", frame.to_csv(index=False).encode(),
                           "revolut_scenario_forecast.csv", "text/csv")
        with st.expander("Current operating assumptions"):
            driver_frame = pd.DataFrame(inputs["drivers"], index=list(range(2026, 2031)))
            for key in ["fee_growth", "interest_growth", "other_growth"]:
                driver_frame[key] += settings["growth_shift"]
            driver_frame["pbt_margin"] += settings["margin_shift"]
            driver_frame["rwa_growth"] += settings["rwa_shift"]
            driver_frame.columns = ["Fee growth", "Interest growth", "Other growth", "PBT margin", "Tax rate", "RWA growth"]
            st.dataframe(driver_frame, width="stretch", column_config={key: st.column_config.NumberColumn(format="percent") for key in driver_frame.columns})

with methods:
    st.subheader("Valuation methodology", anchor=False)
    st.markdown("#### Why FCFE?")
    st.write("For a regulated financial services group, customer deposits are operating liabilities. This model values equity directly using net earnings minus the additional equity capital retained to support RWA growth, rather than a conventional enterprise-value WACC approach.")
    st.latex(r"\mathrm{FCFE}_t=\mathrm{Net\ profit}_t-\max(0,\Delta\mathrm{RWA}_t)\times\mathrm{Capital\ retention\ ratio}")
    st.latex(r"\mathrm{Equity\ value}=\sum_{t=1}^{5}\frac{\mathrm{FCFE}_t}{(1+k_e)^t}+\frac{\mathrm{FCFE}_{2031}}{(k_e-g)(1+k_e)^5}")
    st.write("The 2031 terminal cash flow explicitly recalculates net profit and regulatory reinvestment using the terminal growth and margin assumptions. The exit P/E cross-check instead uses 2030 net profit × the illustrative P/E multiple.")
    st.markdown("#### Base-case reconciliation")
    st.write(f"The base case reads the published workbook's actuals and assumptions. It reproduces a {bn(base_result['equity_dcf'])} perpetuity DCF and a {bn(base_result['equity_exit'])} exit P/E valuation. The base CAPM inputs are {inputs['risk_free']:.1%} risk-free rate, {inputs['equity_risk_premium']:.1%} equity risk premium and {inputs['beta']:.1f} beta. Inputs are illustrative.")
    st.markdown("#### Private financing valuations (context only)")
    left, right = st.columns(2)
    left.metric("November 2025 share sale", f"US$ {inputs['financing_2025']:.0f}bn", border=True)
    right.metric("November 2026 fundraising", f"US$ {inputs['financing_2026']:.0f}bn", border=True)
    st.caption("Different dates and currencies. These figures are not directly comparable with the retrospective GBP DCF and do not determine the forecast.")
    st.markdown("#### Limitations")
    st.write("This is an independent, simplified group-level model, not a regulatory capital forecast. It does not model liquidity or entity-level capital constraints or the release of existing excess CET1. The scenarios, cost of equity and exit multiples are illustrative and not management forecasts, market-calibrated data or predictions.")
    st.markdown("#### Sources")
    st.markdown("""
- [Revolut FY2025 Annual Report, pp. 96–97](https://assets.revolut.com/pdf/annualreport2025.pdf#page=96)
- [FY2025 Pillar 3 disclosures, pp. 5–6](https://assets.revolut.com/pdf/FY25_RGHL_Pillar_3_Report.pdf#page=5)
- [Reports and results](https://www.revolut.com/reports-and-results/)
- [November 2025 financing announcement](https://www.revolut.com/en-FR/news/revolut_completes_fundraising_process_establishing_75_billion_valuation/)
- [November 2026 financing announcement](https://www.revolut.com/en-FR/news/revolut_completes_fundraising_process_establishing_115_billion_valuation/)
- [Damodaran: financial service company value drivers](https://pages.stern.nyu.edu/adamodar/New_Home_Page/littlebook/bankvaluedriver.htm)
- [Revolut wordmark (Wikimedia Commons)](https://commons.wikimedia.org/wiki/File:Revolut_logo.svg), company identification only; the mark belongs to Revolut.
""")

st.caption("Vikas Motwani · Finance Student, NEOMA Business School · Independent financial modelling project")
