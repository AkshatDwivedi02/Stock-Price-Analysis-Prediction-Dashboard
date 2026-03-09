"""
app.py
──────
Entry-point for the Stock Market Analyzer Dashboard.

Run with:
    streamlit run app.py
"""

from __future__ import annotations

import streamlit as st
import plotly.graph_objects as go

from utils.data_fetcher import (
    PERIOD_OPTIONS,
    fetch_stock_data,
    get_company_name,
    dataframe_to_csv,
)
from utils.indicators import (
    add_moving_averages,
    add_rsi,
    calculate_volatility,
    compute_key_metrics,
)
from utils.analysis import generate_ai_summary


# ── Page configuration ──────────────────────────────────────────────────────
st.set_page_config(
    page_title="Stock Market Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS for a premium dark-mode look ─────────────────────────────────
st.markdown(
    """
    <style>
    /* ── Import Google Font ─────────────────────────────────── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    /* ── Global ─────────────────────────────────────────────── */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    .block-container { padding-top: 1.5rem; }

    /* ── Sidebar ────────────────────────────────────────────── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0f23 0%, #1a1a3e 100%);
    }
    section[data-testid="stSidebar"] * {
        color: #e2e8f0 !important;
    }

    /* ── Metric cards ───────────────────────────────────────── */
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #1e1e3f 0%, #2a2a5a 100%);
        border: 1px solid rgba(99, 102, 241, 0.25);
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 4px 24px rgba(0,0,0,0.25);
    }
    div[data-testid="stMetric"] label {
        color: #94a3b8 !important;
        font-weight: 600;
        text-transform: uppercase;
        font-size: 0.72rem;
        letter-spacing: 0.06em;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #e2e8f0 !important;
        font-weight: 700;
    }

    /* ── Section headers ────────────────────────────────────── */
    .section-header {
        font-size: 1.35rem;
        font-weight: 700;
        margin-top: 1.5rem;
        margin-bottom: 0.75rem;
        padding-bottom: 0.4rem;
        border-bottom: 2px solid rgba(99, 102, 241, 0.4);
        color: #c7d2fe;
    }

    /* ── AI insight card ────────────────────────────────────── */
    .ai-card {
        background: linear-gradient(135deg, #1e1e3f 0%, #2d1f5e 100%);
        border: 1px solid rgba(139, 92, 246, 0.35);
        border-radius: 14px;
        padding: 24px 28px;
        margin-top: 8px;
        line-height: 1.75;
        color: #e2e8f0;
    }

    /* ── Info boxes ──────────────────────────────────────────── */
    .info-box {
        background: rgba(30, 30, 63, 0.7);
        border-left: 4px solid #6366f1;
        border-radius: 8px;
        padding: 14px 18px;
        margin: 10px 0;
        color: #cbd5e1;
        font-size: 0.92rem;
        line-height: 1.6;
    }

    /* ── Volatility badge ───────────────────────────────────── */
    .vol-badge {
        display: inline-block;
        padding: 4px 14px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 0.85rem;
    }
    .vol-low    { background: #065f46; color: #6ee7b7; }
    .vol-mod    { background: #78350f; color: #fcd34d; }
    .vol-high   { background: #7f1d1d; color: #fca5a5; }

    /* ── Dividers ───────────────────────────────────────────── */
    hr { border-color: rgba(99,102,241,0.2); }

    /* ── Streamlit tab styling ──────────────────────────────── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0;
        padding: 8px 20px;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ── Sidebar ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📊 Stock Analyzer")
    st.markdown("---")

    ticker_input: str = st.text_input(
        "Ticker Symbol",
        value="AAPL",
        placeholder="e.g. AAPL, TSLA, MSFT",
        help="Enter a valid stock ticker listed on Yahoo Finance.",
    ).strip().upper()

    period_label: str = st.selectbox(
        "Time Range",
        options=list(PERIOD_OPTIONS.keys()),
        index=3,  # default → 1 Year
    )

    st.markdown("---")

    # Chart type selector
    chart_type: str = st.radio(
        "Chart Type",
        options=["Line Chart", "Candlestick Chart"],
        index=0,
    )

    # Overlay toggles
    st.markdown("#### Overlays")
    show_sma = st.checkbox("Moving Averages (SMA 20 / 50)", value=True)
    show_volume = st.checkbox("Volume Bars", value=True)

    st.markdown("---")
    st.markdown(
        "<div style='text-align:center;color:#64748b;font-size:0.78rem;'>"
        "Built with Streamlit · Plotly · yfinance"
        "</div>",
        unsafe_allow_html=True,
    )


# ── Data Loading ────────────────────────────────────────────────────────────
period_code = PERIOD_OPTIONS[period_label]

if not ticker_input:
    st.warning("Please enter a stock ticker symbol in the sidebar.")
    st.stop()

with st.spinner(f"Fetching data for **{ticker_input}** …"):
    df, info = fetch_stock_data(ticker_input, period_code)

if df is None or df.empty:
    st.error(
        f"❌ Could not retrieve data for **{ticker_input}**. "
        "Please check the ticker symbol and try again."
    )
    st.stop()

company = get_company_name(info or {}, ticker_input)

# ── Compute indicators ──────────────────────────────────────────────────────
df = add_moving_averages(df)
df = add_rsi(df)
vol_info = calculate_volatility(df)
metrics = compute_key_metrics(df, info or {})


# ── Header ──────────────────────────────────────────────────────────────────
st.markdown(
    f"<h1 style='margin-bottom:0;color:#e2e8f0;'>"
    f"{company} <span style='color:#6366f1;'>({ticker_input})</span></h1>",
    unsafe_allow_html=True,
)
st.caption(f"Showing {period_label.lower()} of historical data · Last updated from Yahoo Finance")

st.markdown("---")

# ── Key Metrics ─────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">📋 Key Metrics</div>', unsafe_allow_html=True)

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Current Price", f"${metrics['current_price']:,.2f}")
col2.metric(
    "Price Change",
    f"{metrics['price_change_pct']:+.2f}%",
    delta=f"{metrics['price_change_pct']:+.2f}%",
)
col3.metric("Avg Volume", f"{metrics['avg_volume']:,.0f}")
col4.metric("Period High", f"${metrics['high']:,.2f}")
col5.metric("Period Low", f"${metrics['low']:,.2f}")

st.markdown("---")


# ── Price Chart ─────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">📈 Price Chart</div>', unsafe_allow_html=True)

fig = go.Figure()

if chart_type == "Candlestick Chart":
    fig.add_trace(
        go.Candlestick(
            x=df["Date"],
            open=df["Open"],
            high=df["High"],
            low=df["Low"],
            close=df["Close"],
            name="OHLC",
            increasing_line_color="#22c55e",
            decreasing_line_color="#ef4444",
        )
    )
else:
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["Close"],
            mode="lines",
            name="Close",
            line=dict(color="#6366f1", width=2.5),
            fill="tozeroy",
            fillcolor="rgba(99,102,241,0.08)",
        )
    )

# Moving average overlays
if show_sma and "SMA_20" in df.columns:
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["SMA_20"],
            mode="lines",
            name="SMA 20",
            line=dict(color="#f59e0b", width=1.8, dash="dot"),
        )
    )
if show_sma and "SMA_50" in df.columns:
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["SMA_50"],
            mode="lines",
            name="SMA 50",
            line=dict(color="#10b981", width=1.8, dash="dash"),
        )
    )

fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(15,15,35,0.6)",
    xaxis=dict(
        title="Date",
        rangeslider=dict(visible=False),
        gridcolor="rgba(99,102,241,0.1)",
    ),
    yaxis=dict(title="Price (USD)", gridcolor="rgba(99,102,241,0.1)"),
    legend=dict(
        orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
        font=dict(size=12),
    ),
    margin=dict(l=20, r=20, t=40, b=20),
    height=520,
)
st.plotly_chart(fig, use_container_width=True)

# Volume sub-chart
if show_volume:
    vol_fig = go.Figure()
    colors = [
        "#22c55e" if c >= o else "#ef4444"
        for c, o in zip(df["Close"], df["Open"])
    ]
    vol_fig.add_trace(
        go.Bar(x=df["Date"], y=df["Volume"], marker_color=colors, name="Volume")
    )
    vol_fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15,15,35,0.6)",
        xaxis=dict(title="Date", gridcolor="rgba(99,102,241,0.1)"),
        yaxis=dict(title="Volume", gridcolor="rgba(99,102,241,0.1)"),
        margin=dict(l=20, r=20, t=10, b=20),
        height=200,
        showlegend=False,
    )
    st.plotly_chart(vol_fig, use_container_width=True)


# ── Moving Average Explainer ────────────────────────────────────────────────
if show_sma:
    st.markdown(
        '<div class="info-box">'
        "💡 <b>What are Moving Averages?</b><br>"
        "A <b>Simple Moving Average (SMA)</b> smooths out price data by "
        "calculating the average closing price over a set number of days.<br>"
        "• The <b style='color:#f59e0b;'>20-day SMA</b> reacts quickly to "
        "recent price changes and highlights short-term trends.<br>"
        "• The <b style='color:#10b981;'>50-day SMA</b> moves more slowly and "
        "represents the medium-term trend.<br>"
        "When the 20-day crosses <i>above</i> the 50-day (<b>Golden Cross</b>), "
        "it is often seen as a bullish signal.  The reverse (<b>Death Cross</b>) "
        "may indicate bearish momentum."
        "</div>",
        unsafe_allow_html=True,
    )

st.markdown("---")


# ── RSI Chart ───────────────────────────────────────────────────────────────
if "RSI" in df.columns:
    st.markdown('<div class="section-header">📉 Relative Strength Index (RSI)</div>', unsafe_allow_html=True)

    rsi_fig = go.Figure()
    rsi_fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["RSI"],
            mode="lines",
            name="RSI",
            line=dict(color="#a78bfa", width=2),
        )
    )
    # Overbought / Oversold reference lines
    rsi_fig.add_hline(y=70, line_dash="dash", line_color="#ef4444", annotation_text="Overbought (70)")
    rsi_fig.add_hline(y=30, line_dash="dash", line_color="#22c55e", annotation_text="Oversold (30)")
    rsi_fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15,15,35,0.6)",
        xaxis=dict(title="Date", gridcolor="rgba(99,102,241,0.1)"),
        yaxis=dict(title="RSI", range=[0, 100], gridcolor="rgba(99,102,241,0.1)"),
        margin=dict(l=20, r=20, t=10, b=20),
        height=250,
        showlegend=False,
    )
    st.plotly_chart(rsi_fig, use_container_width=True)

    st.markdown(
        '<div class="info-box">'
        "💡 <b>What is RSI?</b><br>"
        "The Relative Strength Index measures the speed and magnitude of "
        "recent price changes.  Values above <b>70</b> suggest the stock "
        "may be <i>overbought</i>; values below <b>30</b> suggest it may "
        "be <i>oversold</i>."
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown("---")


# ── Volatility Section ─────────────────────────────────────────────────────
st.markdown('<div class="section-header">📊 Volatility</div>', unsafe_allow_html=True)

vcol1, vcol2 = st.columns([1, 2])
with vcol1:
    badge_cls = {
        "Low": "vol-low",
        "Moderate": "vol-mod",
        "High": "vol-high",
    }[vol_info["interpretation"]]

    st.metric("Annualised Volatility", f"{vol_info['volatility_pct']}%")
    st.markdown(
        f'<span class="vol-badge {badge_cls}">{vol_info["interpretation"]} Volatility</span>',
        unsafe_allow_html=True,
    )

with vcol2:
    ret_fig = go.Figure()
    ret_fig.add_trace(
        go.Histogram(
            x=vol_info["daily_returns"],
            nbinsx=50,
            marker_color="#6366f1",
            opacity=0.75,
            name="Daily Returns",
        )
    )
    ret_fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15,15,35,0.6)",
        xaxis=dict(title="Daily Return", gridcolor="rgba(99,102,241,0.1)"),
        yaxis=dict(title="Frequency", gridcolor="rgba(99,102,241,0.1)"),
        margin=dict(l=20, r=20, t=10, b=20),
        height=260,
        showlegend=False,
    )
    st.plotly_chart(ret_fig, use_container_width=True)

st.markdown("---")


# ── AI Market Insight ───────────────────────────────────────────────────────
st.markdown('<div class="section-header">🤖 AI Market Insight</div>', unsafe_allow_html=True)

summary = generate_ai_summary(df, vol_info, company_name=company)
st.markdown(f'<div class="ai-card">{summary}</div>', unsafe_allow_html=True)

st.markdown("---")


# ── Download CSV ────────────────────────────────────────────────────────────
st.download_button(
    label="⬇️  Download Historical Data (CSV)",
    data=dataframe_to_csv(df),
    file_name=f"{ticker_input}_{period_code}_data.csv",
    mime="text/csv",
)
