
import os
import datetime as dt

import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px

try:
    from fredapi import Fred
except ImportError:
    Fred = None


# ===========================================================
# CONFIG
# ===========================================================

USE_FAKE_DATA_DEFAULT = False

FRED_SERIES = {
    "fed_funds_rate": "DFF",
    "cpi_all": "CPIAUCSL",
    "core_cpi": "CPILFESL",
    "real_gdp": "GDPC1",
    "unemployment_rate": "UNRATE",
    "sp500": "SP500",
    "breakeven_10y": "T10YIE",
    "t10y": "DGS10",
    "t2y": "DGS2",
}


# ===========================================================
# DATA HELPERS
# ===========================================================

def get_fred_client():
    api_key = os.environ.get("FRED_API_KEY")

    if Fred is None or not api_key:
        return None

    return Fred(api_key=api_key)


def fake_time_series(
    name,
    start,
    end,
    freq="ME",
    base=100,
    noise=1.0,
    trend=0.0
):
    idx = pd.date_range(
        start=start,
        end=end,
        freq=freq
    )

    t = np.arange(len(idx))

    seed = sum(
        (i + 1) * ord(c)
        for i, c in enumerate(name)
    )

    rng = np.random.default_rng(seed)

    values = (
        base
        + trend * t
        + rng.normal(scale=noise, size=len(idx))
    )

    return pd.Series(
        values,
        index=idx,
        name=name
    )


def load_fred_series(fred, series_id, start, end):
    data = fred.get_series(series_id)

    data = data[
        (data.index >= pd.to_datetime(start))
        & (data.index <= pd.to_datetime(end))
    ]

    return data.rename(series_id)


def ensure_monthly(ts):
    return ts.resample("ME").last()


# ===========================================================
# INTEREST RATES
# ===========================================================

def load_interest_rates(use_fake, start, end):

    if use_fake:
        return pd.DataFrame({
            "Policy Rate": fake_time_series(
                "policy_rate", start, end,
                base=2.0, noise=0.15, trend=0.01
            ),
            "2Y Yield": fake_time_series(
                "2y_yield", start, end,
                base=3.0, noise=0.18, trend=0.005
            ),
            "10Y Yield": fake_time_series(
                "10y_yield", start, end,
                base=3.5, noise=0.2, trend=0.003
            ),
        })

    try:
        fred = get_fred_client()

        if fred is None:
            raise ValueError("FRED API unavailable")

        t2y = ensure_monthly(
            load_fred_series(
                fred, FRED_SERIES["t2y"], start, end
            )
        )

        t10y = ensure_monthly(
            load_fred_series(
                fred, FRED_SERIES["t10y"], start, end
            )
        )

        ff = ensure_monthly(
            load_fred_series(
                fred,
                FRED_SERIES["fed_funds_rate"],
                start,
                end
            )
        )

        df = pd.concat([ff, t2y, t10y], axis=1)

        df.columns = [
            "Policy Rate",
            "2Y Yield",
            "10Y Yield"
        ]

        return df

    except Exception as e:
        st.warning(
            f"Interest rates: using simulated data ({e})"
        )
        return load_interest_rates(True, start, end)


# ===========================================================
# INFLATION
# ===========================================================

def load_inflation(use_fake, start, end):

    if use_fake:
        return pd.DataFrame({
            "Headline CPI YoY": fake_time_series(
                "cpi", start, end,
                base=3.0, noise=0.3, trend=0.01
            ),
            "Core CPI YoY": fake_time_series(
                "core_cpi", start, end,
                base=2.5, noise=0.25, trend=0.008
            ),
        })

    try:
        fred = get_fred_client()

        if fred is None:
            raise ValueError("FRED API unavailable")

        history_start = start - pd.DateOffset(months=13)

        cpi = ensure_monthly(
            load_fred_series(
                fred,
                FRED_SERIES["cpi_all"],
                history_start,
                end
            )
        )

        core = ensure_monthly(
            load_fred_series(
                fred,
                FRED_SERIES["core_cpi"],
                history_start,
                end
            )
        )

        cpi_yoy = 100 * (cpi / cpi.shift(12) - 1)

        core_yoy = 100 * (core / core.shift(12) - 1)

        df = pd.concat(
            [cpi_yoy, core_yoy],
            axis=1
        )

        df.columns = [
            "Headline CPI YoY",
            "Core CPI YoY"
        ]

        return df.loc[start:end]

    except Exception as e:
        st.warning(
            f"Inflation: using simulated data ({e})"
        )
        return load_inflation(True, start, end)


# ===========================================================
# ECONOMIC GROWTH
# ===========================================================

def load_growth(use_fake, start, end):

    if use_fake:
        return pd.DataFrame({
            "Real GDP YoY": fake_time_series(
                "gdp_yoy", start, end,
                base=2.0, noise=0.4, trend=0.0
            ),
            "Unemployment Rate": fake_time_series(
                "unemp", start, end,
                base=4.0, noise=0.3, trend=0.005
            ),
        })

    try:
        fred = get_fred_client()

        if fred is None:
            raise ValueError("FRED API unavailable")

        history_start = start - pd.DateOffset(months=15)

        gdp = load_fred_series(
            fred,
            FRED_SERIES["real_gdp"],
            history_start,
            end
        )

        gdp_q = gdp.resample("QE").last()

        gdp_yoy = 100 * (
            gdp_q / gdp_q.shift(4) - 1
        )

        unemployment = ensure_monthly(
            load_fred_series(
                fred,
                FRED_SERIES["unemployment_rate"],
                start,
                end
            )
        )

        df = pd.concat(
            [gdp_yoy, unemployment],
            axis=1
        )

        df.columns = [
            "Real GDP YoY",
            "Unemployment Rate"
        ]

        return df.loc[start:end]

    except Exception as e:
        st.warning(
            f"Growth: using simulated data ({e})"
        )
        return load_growth(True, start, end)


# ===========================================================
# CORPORATE PROFITABILITY
# ===========================================================

def load_corporate_profitability(use_fake, start, end):

    return pd.DataFrame({
        "EPS Growth YoY": fake_time_series(
            "eps_yoy", start, end,
            base=5.0, noise=2.0, trend=0.05
        ),
        "Net Profit Margin": fake_time_series(
            "net_margin", start, end,
            base=10.0, noise=0.7, trend=0.02
        ),
    })


# ===========================================================
# MARGINS
# ===========================================================

def load_margins(use_fake, start, end):

    return pd.DataFrame({
        "Gross Margin": fake_time_series(
            "gross_margin", start, end,
            base=40.0, noise=0.8, trend=0.02
        ),
        "Operating Margin": fake_time_series(
            "op_margin", start, end,
            base=20.0, noise=0.7, trend=0.01
        ),
        "Net Margin": fake_time_series(
            "net_margin_alt", start, end,
            base=15.0, noise=0.6, trend=0.005
        ),
    })


# ===========================================================
# COMMODITIES
# ===========================================================

def load_products_commodities(use_fake, start, end):

    return pd.DataFrame({
        "Oil (Brent)": fake_time_series(
            "oil", start, end,
            base=80.0, noise=5.0, trend=0.02
        ),
        "NatGas": fake_time_series(
            "gas", start, end,
            base=3.0, noise=0.5, trend=0.01
        ),
        "Copper": fake_time_series(
            "copper", start, end,
            base=4.0, noise=0.3, trend=0.01
        ),
    })


# ===========================================================
# EXPECTED GROWTH
# ===========================================================

def load_expected_growth(use_fake, start, end):

    return pd.DataFrame({
        "10Y Breakeven Inflation": fake_time_series(
            "breakeven", start, end,
            base=2.2, noise=0.15, trend=0.005
        ),
        "2s10s Term Spread": fake_time_series(
            "term_spread", start, end,
            base=0.5, noise=0.2, trend=-0.003
        ),
        "Business Confidence Index": fake_time_series(
            "biz_conf", start, end,
            base=100.0, noise=2.0, trend=0.05
        ),
    })


# ===========================================================
# PLOTTING HELPERS
# ===========================================================

def plot_timeseries(df, title, ylabel=""):

    if df.empty or not df.notna().any().any():
        st.info("No data available for this period.")
        return

    fig = px.line(
        df,
        title=title,
        labels={
            "value": ylabel,
            "index": "Date",
            "variable": ""
        },
    )

    fig.update_layout(
        hovermode="x unified",
        template="plotly_white",
        legend_title_text="",
        height=450
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


def kpi_row_from_df(df, labels=None, suffix=""):

    if df.empty or len(df.columns) == 0:
        st.info("No data available.")
        return

    cols = st.columns(len(df.columns))

    for i, name in enumerate(df.columns):

        series = df[name].dropna()

        label = (
            labels.get(name, name)
            if labels else name
        )

        if series.empty:
            cols[i].metric(
                label=label,
                value="N/A"
            )
            continue

        value = series.iloc[-1]

        delta = None

        if len(series) >= 2:
            change = value - series.iloc[-2]
            delta = f"{change:+.2f}"

        cols[i].metric(
            label=label,
            value=f"{value:.2f}{suffix}",
            delta=delta
        )


# ===========================================================
# STREAMLIT APP
# ===========================================================

def main():

    st.set_page_config(
        page_title="Macro Dashboard",
        page_icon="📊",
        layout="wide"
    )

    st.title("📊 Macro Trading Dashboard")

    # Sidebar

    st.sidebar.header("Filters")

    country = st.sidebar.selectbox(
        "Country / Region",
        ["US", "Eurozone", "Global"],
        index=0
    )

    end_date = st.sidebar.date_input(
        "End date",
        dt.date.today()
    )

    start_date = st.sidebar.date_input(
        "Start date",
        end_date - dt.timedelta(days=5 * 365)
    )

    use_fake_data = st.sidebar.checkbox(
        "Use demo data (no external API)",
        value=USE_FAKE_DATA_DEFAULT
    )

    st.sidebar.markdown("---")

    st.sidebar.caption(
        "Set FRED_API_KEY in your environment "
        "to enable real US macro data."
    )

    if start_date >= end_date:
        st.error("Start date must be before end date.")
        st.stop()

    if not os.environ.get("FRED_API_KEY"):
        use_fake_data = True

    if Fred is None:
        use_fake_data = True

    if country != "US":
        st.warning(
            "Real data sources are currently US-only. "
            "This region uses simulated data."
        )
        use_fake_data = True

    if use_fake_data:
        st.warning(
            "DEMO MODE — Simulated data. "
            "Do not use for real trading decisions."
        )
    else:
        st.sidebar.success("FRED API configured")

    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date)

    # Load data

    rates = load_interest_rates(
        use_fake_data, start, end
    )

    infl = load_inflation(
        use_fake_data, start, end
    )

    growth = load_growth(
        use_fake_data, start, end
    )

    profits = load_corporate_profitability(
        use_fake_data, start, end
    )

    margins = load_margins(
        use_fake_data, start, end
    )

    commodities = load_products_commodities(
        use_fake_data, start, end
    )

    profitability2 = profits.copy()

    exp_growth = load_expected_growth(
        use_fake_data, start, end
    )

    # Dashboard tabs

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

    # -------------------------------------------------------
    # OVERVIEW
    # -------------------------------------------------------

    with tabs[0]:

        st.subheader(f"Macro Overview – {country}")

        st.markdown("### Key Rates")

        kpi_row_from_df(
            rates[
                ["Policy Rate", "2Y Yield", "10Y Yield"]
            ],
            suffix="%"
        )

        st.markdown("### Inflation & Growth")

        combo = pd.concat([
            infl[
                ["Headline CPI YoY", "Core CPI YoY"]
            ],
            growth[
                ["Real GDP YoY", "Unemployment Rate"]
            ],
        ], axis=1)

        kpi_row_from_df(combo, suffix="%")

        st.markdown("### Commodities Snapshot")

        st.caption("Simulated commodity prices.")

        kpi_row_from_df(commodities)

        st.markdown(
            "### Expected Growth & Sentiment"
        )

        st.caption("Simulated indicators.")

        kpi_row_from_df(exp_growth)

        st.markdown("---")

        col1, col2 = st.columns(2)

        with col1:
            plot_timeseries(
                rates,
                "Policy Rate & Yield Curve",
                "%"
            )

        with col2:
            plot_timeseries(
                infl,
                "Inflation (YoY)",
                "%"
            )

        col3, col4 = st.columns(2)

        with col3:
            plot_timeseries(
                growth,
                "Economic Growth",
                "%"
            )

        with col4:
            plot_timeseries(
                commodities,
                "Commodities — Simulated",
                "Price"
            )

    # -------------------------------------------------------
    # INTEREST RATES
    # -------------------------------------------------------

    with tabs[1]:

        st.subheader("Interest Rates")

        st.write(
            "Policy rate, yield curve, and rate dynamics."
        )

        kpi_row_from_df(rates, suffix="%")

        st.markdown("---")

        plot_timeseries(
            rates,
            "Interest Rates & Yield Curve",
            "%"
        )

        spread = pd.DataFrame({
            "2s10s Spread":
                rates["10Y Yield"] - rates["2Y Yield"]
        })

        plot_timeseries(
            spread,
            "Yield Curve Spread (10Y - 2Y)",
            "Percentage points"
        )

    # -------------------------------------------------------
    # INFLATION
    # -------------------------------------------------------

    with tabs[2]:

        st.subheader("Inflation")

        kpi_row_from_df(infl, suffix="%")

        st.markdown("---")

        plot_timeseries(
            infl,
            "Headline vs Core Inflation (YoY)",
            "%"
        )

    # -------------------------------------------------------
    # CORPORATE PROFITABILITY
    # -------------------------------------------------------

    with tabs[3]:

        st.subheader("Corporate Profitability")

        st.caption(
            "Simulated EPS and profit margin series."
        )

        kpi_row_from_df(profits, suffix="%")

        st.markdown("---")

        plot_timeseries(
            profits,
            "EPS Growth & Net Profit Margin",
            "%"
        )

    # -------------------------------------------------------
    # MARGINS
    # -------------------------------------------------------

    with tabs[4]:

        st.subheader("Margins")

        st.caption("Simulated corporate margins.")

        kpi_row_from_df(margins, suffix="%")

        st.markdown("---")

        plot_timeseries(
            margins,
            "Corporate Margins",
            "%"
        )

    # -------------------------------------------------------
    # PROFITABILITY
    # -------------------------------------------------------

    with tabs[5]:

        st.subheader("Profitability")

        st.caption(
            "Simulated profitability indicators."
        )

        kpi_row_from_df(
            profitability2,
            suffix="%"
        )

        st.markdown("---")

        plot_timeseries(
            profitability2,
            "Profitability Indicators",
            "%"
        )

    # -------------------------------------------------------
    # GROWTH
    # -------------------------------------------------------

    with tabs[6]:

        st.subheader("Growth")

        kpi_row_from_df(growth, suffix="%")

        st.markdown("---")

        plot_timeseries(
            growth,
            "Real GDP YoY & Unemployment",
            "%"
        )

    # -------------------------------------------------------
    # EXPECTED GROWTH
    # -------------------------------------------------------

    with tabs[7]:

        st.subheader("Expected Growth")

        st.caption(
            "Simulated proxies: term spread, "
            "breakeven inflation, and sentiment."
        )

        kpi_row_from_df(exp_growth)

        st.markdown("---")

        plot_timeseries(
            exp_growth,
            "Expected Growth Proxies"
        )


if __name__ == "__main__":
    main()
