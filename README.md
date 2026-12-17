
# 📊 Macro Trading Dashboard

An interactive macroeconomic dashboard built with Python, Streamlit,
and Plotly, designed for macroeconomic research, financial market
analysis, and trading decision support.

The dashboard brings together key economic indicators to help users
understand monetary policy, inflation, economic growth, corporate
profitability, and market expectations.

---

## 🚀 Features

- Interactive macroeconomic charts
- Real economic data through the FRED API
- Customizable historical date ranges
- Regional selection
- Key performance indicators (KPIs)
- Yield curve and interest rate analysis
- Inflation and economic growth monitoring
- Commodity price monitoring (simulated)
- Demo mode without an API key
- Automatic fallback when external data is unavailable

---

## 📈 Dashboard Modules

| Module | Description | Data Source |
|---|---|---|
| Overview | Consolidated macroeconomic overview | Mixed |
| Interest Rates | Fed Funds Rate, 2Y and 10Y Treasury yields | FRED |
| Inflation | Headline CPI and Core CPI YoY | FRED |
| Corporate Profitability | EPS growth and net profit margins | Simulated |
| Margins | Gross, operating, and net margins | Simulated |
| Profitability | Corporate profitability indicators | Simulated |
| Growth | Real GDP growth and unemployment | FRED |
| Expected Growth | Breakeven inflation, yield spread, and business confidence | Simulated |
| Commodities | Brent crude oil, natural gas, and copper | Simulated |

---

## 🛠️ Technology Stack

- **Python** — Application logic and data processing
- **Streamlit** — Interactive web interface
- **Pandas** — Time-series analysis
- **NumPy** — Numerical calculations
- **Plotly** — Interactive data visualization
- **FRED API** — Macroeconomic data

---

## 📂 Project Structure

    Macro-Dashboard/
    ├── macro_dashboard.py
    ├── requirements.txt
    ├── README.md
    └── .devcontainer/

---

## ⚙️ Installation

### 1. Requirements

Python 3.10 or higher is recommended.

### 2. Navigate to the project directory

    cd ~/Desktop/Macro-Dashboard

### 3. Create a virtual environment (recommended)

    python3 -m venv .venv

Activate the environment on macOS or Linux:

    source .venv/bin/activate

On Windows:

    .venv\Scripts\activate

### 4. Install dependencies

    pip install -r requirements.txt

Alternatively, install the core dependencies manually:

    pip install streamlit pandas numpy plotly fredapi

---

## 🔑 FRED API Configuration

The dashboard uses the Federal Reserve Economic Data (FRED)
API to retrieve real US macroeconomic indicators.

### 1. Obtain a free API key

Visit:

https://fred.stlouisfed.org/docs/api/api_key.html

Create an account and request an API key.

### 2. Configure your API key

On macOS or Linux:

    export FRED_API_KEY="YOUR_API_KEY"

On Windows PowerShell:

    $env:FRED_API_KEY="YOUR_API_KEY"

Never publish your API key or commit it to GitHub.

If no API key is configured, the dashboard automatically
switches to simulated data.

---

## ▶️ Running the Application

Launch the dashboard:

    streamlit run macro_dashboard.py

Open the following address in your browser:

    http://localhost:8501

To stop the application, press Ctrl + C in your terminal.

---

## 🌐 Real Data Sources

| Indicator | FRED Series ID |
|---|---|
| Federal Funds Rate | DFF |
| 2-Year Treasury Yield | DGS2 |
| 10-Year Treasury Yield | DGS10 |
| Consumer Price Index | CPIAUCSL |
| Core Consumer Price Index | CPILFESL |
| Real Gross Domestic Product | GDPC1 |
| Unemployment Rate | UNRATE |

Source: Federal Reserve Bank of St. Louis.

https://fred.stlouisfed.org/

---

## 📐 Methodology

### Year-over-Year Inflation

    CPI YoY = ((CPI_t / CPI_t-12) - 1) × 100

### Real GDP Growth

    GDP YoY = ((GDP_t / GDP_t-4) - 1) × 100

GDP growth is calculated using quarterly observations.

### Yield Curve Spread

    2s10s Spread = 10-Year Yield - 2-Year Yield

- Positive spread: upward-sloping yield curve.
- Negative spread: inverted yield curve.
- Near-zero spread: relatively flat yield curve.

### Data Frequency

- Monthly observations: ME (Month End)
- Quarterly observations: QE (Quarter End)

The application uses updated Pandas frequency aliases
instead of the deprecated M and Q aliases.

---

## 🎯 Use Cases

- Global macroeconomic research
- Monetary policy analysis
- Business cycle monitoring
- Inflation trend analysis
- Fixed-income market research
- Cross-asset research
- Portfolio allocation research
- Educational financial analysis

---

## ⚠️ Current Limitations

- Real macroeconomic data is currently limited to the United States.
- Eurozone and Global modes use simulated data.
- Corporate profitability and margins are simulated.
- Commodity prices are simulated.
- Expected growth indicators are simulated.
- FRED connection failures may trigger simulated data fallback.
- Economic data may be delayed or revised by the original provider.
- The application does not execute trades.
- No predictive trading model is currently implemented.

Simulated data must not be interpreted as actual market data.

---

## 🗺️ Development Roadmap

### Phase 1 — Data Infrastructure

- [x] FRED API integration
- [x] Interactive dashboard
- [x] Historical date filters
- [x] Interest rate monitoring
- [x] Inflation monitoring
- [x] Economic growth monitoring
- [x] Yield curve spread analysis
- [x] Pandas frequency compatibility
- [ ] Data caching
- [ ] Real commodity prices
- [ ] Real corporate earnings data

### Phase 2 — Global Macro Coverage

- [ ] European Central Bank (ECB) integration
- [ ] Swiss National Bank (SNB) integration
- [ ] Bank of England (BoE) integration
- [ ] Bank of Japan (BoJ) integration
- [ ] OECD data integration
- [ ] International Monetary Fund (IMF) integration
- [ ] Global liquidity monitoring
- [ ] Foreign exchange monitoring
- [ ] Sovereign bond yield comparisons

### Phase 3 — Market Intelligence

- [ ] Economic surprise index
- [ ] Economic calendar
- [ ] Market sentiment indicators
- [ ] Credit spreads
- [ ] Volatility monitoring
- [ ] Cross-asset correlations
- [ ] Financial conditions index
- [ ] Central bank policy expectations

### Phase 4 — Quantitative Macro Analysis

- [ ] Macro regime detection
- [ ] Business cycle classification
- [ ] Recession probability models
- [ ] Economic forecasting
- [ ] Quantitative scoring system
- [ ] Historical strategy backtesting
- [ ] Portfolio risk monitoring
- [ ] Automated macroeconomic reports
- [ ] Custom alerts

---

## 🔧 Troubleshooting

### Invalid frequency: M

Recent Pandas versions require updated frequency aliases:

    M → ME
    Q → QE

Make sure you are using the corrected dashboard code.

### Streamlit command not found

Install Streamlit:

    python3 -m pip install streamlit

Alternatively, launch the application using:

    python3 -m streamlit run macro_dashboard.py

### FRED API unavailable

- Verify your API key.
- Check your internet connection.
- Confirm that fredapi is installed.
- Restart Streamlit after configuring your API key.

---

## 🤝 Contributing

Contributions are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Test your changes.
5. Submit a pull request.

---

## ⚖️ Disclaimer

This project is intended for educational, informational,
and financial research purposes only.

It does not constitute financial or investment advice.
The accuracy, completeness, and timeliness of the data
are not guaranteed.

Users are responsible for independently verifying data
before making any investment or trading decisions.

---

## 📄 License

License to be determined by the project owner.

---

**Macro Trading Dashboard**

*From economic data to macroeconomic intelligence.*
