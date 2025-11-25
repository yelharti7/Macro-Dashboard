import os
import datetime as dt

import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import plotly.express as px

try:
    from fredapi import Fred
except ImportError:
    Fred = None

# -----------------------------------------------------------
# CONFIG
# -----------------------------------------------------------

USE_FAKE_DATA_DEFAULT = False  # you can override from sidebar

# some default FRED series IDs (US)
FRED_SERIES = {
    "fed_funds_rate": "DFF",          # Effective Federal Funds Rate
    "cpi_all": "CPIAUCSL",            # CPI All Urban Consumers
    "core_cpi": "CPILFESL",           # Core CPI
    "real_gdp": "GDPC1",              # Real GDP
    "unemployment_rate": "UNRATE",    # Unemployment rate
    "sp500": "SP500",                 # S&P 500 index
    "breakeven_10y": "T10YIE",        # 10-Year Breakeven Inflation Rate
    "t10y": "DGS10",                  # 10-Year Treasury Constant Maturity
    "t2y": "DGS2",                    # 2-Year Treasury Constant Maturity
}

# -----------------------------------------------------------
# DATA HELPERS
# -----------------------------------------------------------

def get_fred_client():
    """Return a FRED client if API key + library available, else None."""
    api_key = os.environ.get("FRED_API_KEY")
    if Fred is None or api_key is None:
        return None
    return Fred(api_key=api_key)


def fake_time_series(name, start, end, freq="M", base=100, noise=1.0, trend=0.0):
    """Generate fake but smooth-ish data for layout/testing."""
    idx = pd.date_range(start=start, end=end, freq=freq)
    t = np.arange(len(idx))
    values = base + trend * t + np.random.normal(scale=noise, size=len(idx))
    return pd.Series(values, index=idx, name=name)


def load_fred_series(fred, series_id, start, end):
    """Load a single series from FRED within a date range."""
    data = fred.get_series(series_id)
    data = data[(data.index >= pd.to_datetime(start)) & (data.index <= pd.to_datetime(end))]
    return data.rename(series_id)


def ensure_monthly(ts):
    """Resample to monthly for plotting/consistency."""
    return ts.resample("M").last()


# -----------------------------------------------------------
# SECTION-SPECIFIC LOADERS
# -----------------------------------------------------------

def load_interest_rates(use_fake, start, end):
    if use_fake:
        return pd.DataFrame({
            "Policy Rate": fake_time_series("policy_rate", start, end, base=2.0, noise=0.15, trend=0.01),
            "2Y Yield": fake_time_series("2y_yield", start, end, base=3.0, noise=0.18, trend=0.005),
            "10Y Yield": fake_time_series("10y_yield", start, end, base=3.5, noise=0.2, trend=0.003),
        })
    fred = get_fred_client()
    if fred is None:
        return load_interest_rates(True, start, end)  # fallback

    t2y = ensure_monthly(load_fred_series(fred, FRED_SERIES["t2y"], start, end))
    t10y = ensure_monthly(load_fred_series(fred, FRED_SERIES["t10y"], start, end))
    ff = ensure_monthly(load_fred_series(fred, FRED_SERIES["fed_funds_rate"], start, end))

    df = pd.concat([ff, t2y, t10y], axis=1)
    df.columns = ["Policy Rate", "2Y Yield", "10Y Yield"]
    return df


def load_inflation(use_fake, start, end):
    if use_fake:
        return pd.DataFrame({
            "Headline CPI YoY": fake_time_series("cpi", start, end, base=3.0, noise=0.3, trend=0.01),
            "Core CPI YoY": fake_time_series("core_cpi", start, end, base=2.5, noise=0.25, trend=0.008),
        })
    fred = get_fred_client()
    if fred is None:
        return load_inflation(True, start, end)

    cpi = ensure_monthly(load_fred_series(fred, FRED_SERIES["cpi_all"], start, end))
    core = ensure_monthly(load_fred_series(fred, FRED_SERIES["core_cpi"], start, end))

    # convert to YoY % change
    cpi_yoy = 100 * (cpi / cpi.shift(12) - 1)
    core_yoy = 100 * (core / core.shift(12) - 1)
    df = pd.concat([cpi_yoy, core_yoy], axis=1)
    df.columns = ["Headline CPI YoY", "Core CPI YoY"]
    return df


def load_growth(use_fake, start, end):
    if use_fake:
        return pd.DataFrame({
            "Real GDP YoY": fake_time_series("gdp_yoy", start, end, base=2.0, noise=0.4, trend=0.0),
            "Unemployment Rate": fake_time_series("unemp", start, end, base=4.0, noise=0.3, trend=0.005),
        })
    fred = get_fred_client()
    if fred is None:
        return load_growth(True, start, end)

    gdp = load_fred_series(fred, FRED_SERIES["real_gdp"], start, end)
    gdp_q = gdp.resample("Q").last()
    gdp_yoy = 100 * (gdp_q / gdp_q.shift(4) - 1)
    u = ensure_monthly(load_fred_series(fred, FRED_SERIES["unemployment_rate"], start, end))
    df = pd.concat([gdp_yoy, u], axis=1)
    df.columns = ["Real GDP YoY", "Unemployment Rate"]
    return df


def load_corporate_profitability(use_fake, start, end):
    # For now we use fake data – later you can plug in FactSet, Bloomberg, or your DB.
    return pd.DataFrame({
        "EPS Growth YoY": fake_time_series("eps_yoy", start, end, base=5.0, noise=2.0, trend=0.05),
        "Net Profit Margin": fake_time_series("net_margin", start, end, base=10.0, noise=0.7, trend=0.02),
    })


def load_margins(use_fake, start, end):
    return pd.DataFrame({
        "Gross Margin": fake_time_series("gross_margin", start, end, base=40.0, noise=0.8, trend=0.02),
        "Operating Margin": fake_time_series("op_margin", start, end, base=20.0, noise=0.7, trend=0.01),
        "Net Margin": fake_time_series("net_margin", start, end, base=15.0, noise=0.6, trend=0.005),
    })


def load_products_commodities(use_fake, start, end):
    # Later you can replace by yfinance or a commodities API
    return pd.DataFrame({
        "Oil (Brent)": fake_time_series("oil", start, end, base=80.0, noise=5.0, trend=0.02),
        "NatGas": fake_time_series("gas", start, end, base=3.0, noise=0.5, trend=0.01),
        "Copper": fake_time_series("copper", start, end, base=4.0, noise=0.3, trend=0.01),
    })


def load_expected_growth(use_fake, start, end):
    # Proxies: breakeven inflation, term spread, sentiment – all fake for now
    return pd.DataFrame({
        "10Y Breakeven Inflation": fake_time_series("breakeven", start, end, base=2.2, noise=0.15, trend=0.005),
        "2s10s Term Spread": fake_time_series("term_spread", start, end, base=0.5, noise=0.2, trend=-0.003),
        "Business Confidence Index": fake_time_series("biz_conf", start, end, base=100.0, noise=2.0, trend=0.05),
    })


# -----------------------------------------------------------
# PLOTTING HELPERS
# -----------------------------------------------------------

def plot_timeseries(df, title, ylabel=""):
    fig = px.line(
        df,
        title=title,
        labels={"value": ylabel, "index": "Date", "variable": ""},
    )
    fig.update_layout(
        hovermode="x unified",
        template="plotly_white",
        legend_title_text=""
    )
    st.plotly_chart(fig, use_container_width=True)


def kpi_row_from_df(df, labels=None, suffix=""):
    last = df.dropna().iloc[-1]
    cols = st.columns(len(last))
    for i, (name, value) in enumerate(last.items()):
        label = labels.get(name, name) if labels else name
        cols[i].metric(label=label, value=f"{value:.2f}{suffix}")


# -----------------------------------------------------------
# STREAMLIT APP
# -----------------------------------------------------------

def main():
    st.set_page_config(page_title="Macro Dashboard", layout="wide")
    st.title("📊 Macro Trading Dashboard")

    # Sidebar filters
    st.sidebar.header("Filters")

    country = st.sidebar.selectbox("Country / Region", ["US", "Eurozone", "Global"], index=0)

    end_date = st.sidebar.date_input("End date", dt.date.today())
    start_date = st.sidebar.date_input("Start date", end_date - dt.timedelta(days=5 * 365))

    use_fake_data = st.sidebar.checkbox(
        "Use demo data (no external API)",
        value=USE_FAKE_DATA_DEFAULT
    )

    st.sidebar.markdown("---")
    st.sidebar.caption(
        "Tip: set `FRED_API_KEY` in your environment to enable real US macro data from FRED "
        "(and uncheck demo mode)."
    )

    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date)

    # Load all sections
    rates = load_interest_rates(use_fake_data, start, end)
    infl = load_inflation(use_fake_data, start, end)
    growth = load_growth(use_fake_data, start, end)
    profits = load_corporate_profitability(use_fake_data, start, end)
    margins = load_margins(use_fake_data, start, end)
    profitability2 = load_corporate_profitability(use_fake_data, start, end)
    exp_growth = load_expected_growth(use_fake_data, start, end)

    # TABS
    tabs = st.tabs([
        "Overview",
        "Interest Rates",
        "Inflation",
        "Corporate Profitability",
        "Margins",
        "Profitability",
        "Growth",
        "Expected Growth",
    ])

    # -------------------- OVERVIEW --------------------
    with tabs[0]:
        st.subheader(f"Macro Overview – {country}")

        st.markdown("### Key Rates")
        kpi_row_from_df(rates[["Policy Rate", "2Y Yield", "10Y Yield"]], suffix="%")

        st.markdown("### Inflation & Growth")
        combo = pd.concat([
            infl[["Headline CPI YoY", "Core CPI YoY"]],
            growth[["Real GDP YoY", "Unemployment Rate"]],
        ], axis=1)
        kpi_row_from_df(combo, suffix="%")

        st.markdown("### Commodities Snapshot")
        kpi_row_from_df(profitability2, suffix="")

        st.markdown("### Expected Growth & Sentiment")
        kpi_row_from_df(exp_growth, suffix="")

        st.markdown("---")
        col1, col2 = st.columns(2)
        with col1:
            plot_timeseries(rates[["Policy Rate", "2Y Yield", "10Y Yield"]], "Policy Rate & Yield Curve", "%")
        with col2:
            plot_timeseries(infl[["Headline CPI YoY", "Core CPI YoY"]], "Inflation (YoY)", "%")

    # -------------------- INTEREST RATES --------------------
    with tabs[1]:
        st.subheader("Interest Rates")
        st.write("Policy rate, yield curve, and rate dynamics.")
        kpi_row_from_df(rates, suffix="%")
        st.markdown("---")
        plot_timeseries(rates, "Interest Rates & Yield Curve", "%")

    # -------------------- INFLATION --------------------
    with tabs[2]:
        st.subheader("Inflation")
        kpi_row_from_df(infl, suffix="%")
        st.markdown("---")
        plot_timeseries(infl, "Headline vs Core Inflation (YoY)", "%")

    # -------------------- CORPORATE PROFITABILITY --------------------
    with tabs[3]:
        st.subheader("Corporate Profitability")
        st.caption("Currently synthetic EPS/margin series – plug in your own equity data source.")
        kpi_row_from_df(profits, suffix="%")
        st.markdown("---")
        plot_timeseries(profits, "EPS Growth & Net Profit Margin", "%")

    # -------------------- MARGINS --------------------
    with tabs[4]:
        st.subheader("Margins")
        kpi_row_from_df(margins, suffix="%")
        st.markdown("---")
        plot_timeseries(margins, "Corporate Margins", "%")

   # -------------------- PROFITABILITY --------------------
    with tabs[5]:
        st.subheader("Profitability")
        st.caption("Second profitability panel (sector-level, index-level, or custom metrics).")
        kpi_row_from_df(profitability2, suffix="%")
        st.markdown("---")
        plot_timeseries(profitability2, "Profitability Indicators", "%")

    # -------------------- GROWTH --------------------
    with tabs[6]:
        st.subheader("Growth")
        kpi_row_from_df(growth, suffix="%")
        st.markdown("---")
        plot_timeseries(growth, "Real GDP YoY & Unemployment", "%")

    # -------------------- EXPECTED GROWTH --------------------
    with tabs[7]:
        st.subheader("Expected Growth")
        st.caption("Proxies: term spread, breakeven inflation, sentiment.")
        kpi_row_from_df(exp_growth)
        st.markdown("---")
        plot_timeseries(exp_growth, "Expected Growth Proxies", "")


if __name__ == "__main__":
    main()