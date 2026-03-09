"""
indicators.py
─────────────
Technical-indicator calculations used by the dashboard.

All functions accept a Pandas DataFrame that **must** contain at least
a ``Close`` column (and ``Date`` for time-series plots).

Indicators implemented
~~~~~~~~~~~~~~~~~~~~~~
* **Simple Moving Averages (SMA)** — 20-day and 50-day.
* **Relative Strength Index (RSI)** — 14-period by default.
* **Daily Returns & Volatility** — annualised standard-deviation measure.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


# ── Moving Averages ─────────────────────────────────────────────────────────

def add_moving_averages(
    df: pd.DataFrame,
    short_window: int = 20,
    long_window: int = 50,
) -> pd.DataFrame:
    """Append SMA columns to *df* **in-place** and return it.

    Columns added:
        ``SMA_20`` — short-window simple moving average.
        ``SMA_50`` — long-window simple moving average.
    """
    df[f"SMA_{short_window}"] = df["Close"].rolling(window=short_window).mean()
    df[f"SMA_{long_window}"] = df["Close"].rolling(window=long_window).mean()
    return df


# ── RSI ─────────────────────────────────────────────────────────────────────

def add_rsi(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
    """Calculate the Relative Strength Index and add it as ``RSI`` column.

    Uses the *exponential-weighted* (Wilder) smoothing method, which is the
    industry standard.
    """
    delta = df["Close"].diff()

    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)

    avg_gain = gain.ewm(alpha=1 / period, min_periods=period).mean()
    avg_loss = loss.ewm(alpha=1 / period, min_periods=period).mean()

    rs = avg_gain / avg_loss
    df["RSI"] = 100 - (100 / (1 + rs))
    return df


# ── Volatility ──────────────────────────────────────────────────────────────

def calculate_volatility(df: pd.DataFrame) -> dict:
    """Compute annualised volatility from daily log-returns.

    Returns a dict with:
        ``daily_returns`` — Series of pct-change returns.
        ``volatility_pct`` — Annualised volatility as a percentage.
        ``interpretation`` — Human-readable label (Low / Moderate / High).
    """
    daily_returns: pd.Series = df["Close"].pct_change().dropna()
    std_dev: float = daily_returns.std()
    annualised_vol: float = std_dev * np.sqrt(252)  # 252 trading days/year
    volatility_pct: float = round(annualised_vol * 100, 2)

    # Classify the volatility level.
    if volatility_pct < 20:
        interpretation = "Low"
    elif volatility_pct < 40:
        interpretation = "Moderate"
    else:
        interpretation = "High"

    return {
        "daily_returns": daily_returns,
        "volatility_pct": volatility_pct,
        "interpretation": interpretation,
    }


# ── Key Metrics ─────────────────────────────────────────────────────────────

def compute_key_metrics(df: pd.DataFrame, info: dict) -> dict:
    """Derive the key metrics displayed in the dashboard header cards.

    Parameters
    ----------
    df : DataFrame
        Historical OHLCV data.  Must contain ``Close`` and ``Volume`` columns.
    info : dict
        Company metadata dict from yfinance.

    Returns
    -------
    dict with keys:
        ``current_price``, ``price_change_pct``, ``avg_volume``,
        ``high``, ``low``.
    """
    current_price = round(float(df["Close"].iloc[-1]), 2)
    start_price = float(df["Close"].iloc[0])
    price_change_pct = round(((current_price - start_price) / start_price) * 100, 2)

    avg_volume = int(df["Volume"].mean())
    high = round(float(df["High"].max()), 2)
    low = round(float(df["Low"].min()), 2)

    return {
        "current_price": current_price,
        "price_change_pct": price_change_pct,
        "avg_volume": avg_volume,
        "high": high,
        "low": low,
    }
