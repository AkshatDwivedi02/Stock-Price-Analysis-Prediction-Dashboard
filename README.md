# 📊 Stock Market Analyzer Dashboard

A **production-quality**, interactive stock market analysis dashboard built with **Python**, **Streamlit**, **Plotly**, and **yfinance**. Analyse any publicly traded stock with real-time data, technical indicators, and an AI-powered market insight summary — all from your browser.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔍 **Stock Lookup** | Enter any valid ticker symbol (AAPL, TSLA, MSFT …) |
| 📈 **Interactive Price Chart** | Line chart *and* candlestick chart with Plotly |
| 📊 **Moving Averages** | 20-day & 50-day SMA overlays with educational tooltips |
| 📉 **RSI Indicator** | 14-period Relative Strength Index with overbought/oversold zones |
| 🎯 **Volatility Analysis** | Annualised volatility with daily-return histogram |
| 🏷️ **Key Metrics Panel** | Current price, price change %, avg volume, period high/low |
| 🤖 **AI Market Insight** | Rule-based summary of trend, crossover signals & volatility |
| ⬇️ **CSV Export** | Download historical data with one click |
| 🌙 **Dark Mode UI** | Sleek, professional dark theme out of the box |

---

## 🛠️ Tech Stack

- **Python 3.10+**
- **Streamlit** — web UI framework
- **Plotly** — interactive charting
- **yfinance** — Yahoo Finance market data API
- **Pandas / NumPy** — data manipulation & calculations

---

## 📁 Project Structure

```
Stock-Price-Analysis-Prediction-Dashboard/
│
├── app.py                  # Main Streamlit dashboard
├── requirements.txt        # Python dependencies
├── README.md               # This file
│
└── utils/
    ├── __init__.py
    ├── data_fetcher.py     # yfinance data retrieval & validation
    ├── indicators.py       # SMA, RSI, volatility, key metrics
    └── analysis.py         # AI market insight generator
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.10** or newer
- **pip** package manager

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/Stock-Price-Analysis-Prediction-Dashboard.git
cd Stock-Price-Analysis-Prediction-Dashboard

# 2. (Recommended) Create a virtual environment
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch the dashboard
streamlit run app.py
```

The app will open automatically at **http://localhost:8501**.

---

## 📸 Screenshots

> **Tip:** Replace the placeholders below with your own screenshots.

| Dashboard Overview | AI Insight Panel |
|---|---|
| *screenshot_1.png* | *screenshot_2.png* |

---

## 🎮 Example Usage

1. Open the sidebar and enter a ticker symbol, e.g. **AAPL**.
2. Select a time range (1 Month → 5 Years).
3. Toggle between **Line Chart** and **Candlestick Chart**.
4. Enable **Moving Averages** and **Volume Bars** overlays.
5. Scroll down to view:
   - Key metrics (price, change %, volume, high, low)
   - RSI indicator with overbought/oversold zones
   - Volatility histogram & interpretation
   - AI-generated market insight summary
6. Click **Download Historical Data (CSV)** to export.

---

## 🔮 Future Improvements

- [ ] **MACD indicator** — Moving Average Convergence Divergence
- [ ] **Bollinger Bands** overlay
- [ ] **LLM-powered insights** — integrate OpenAI / Gemini for richer analysis
- [ ] **Stock comparison mode** — compare two tickers side-by-side
- [ ] **Portfolio tracker** — track multiple holdings with P&L
- [ ] **News sentiment** — aggregate headlines & sentiment score
- [ ] **Watchlist** — save favourite tickers with alerts
- [ ] **Deployment** — one-click deploy to Streamlit Cloud / Railway

---

## 📄 License

This project is open-source and available under the [MIT License](LICENSE).

---

<p align="center">
  Made with ❤️ using Python · Streamlit · Plotly · yfinance
</p>