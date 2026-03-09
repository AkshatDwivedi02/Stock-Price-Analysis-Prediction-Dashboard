"""
data_fetcher.py
───────────────
Handles all communication with the yfinance API.

Responsibilities:
  • Fetch historical OHLCV data for a given ticker and period.
  • Retrieve real-time quote metadata (company name, sector, etc.).
  • Validate that a user-supplied ticker symbol actually exists.
  • Provide a helper to export data as CSV bytes for in-app downloads.
"""

from __future__ import annotations

from typing import Optional, Tuple

import pandas as pd
import yfinance as yf


# ── Period mapping ──────────────────────────────────────────────────────────
# Maps human-readable labels (shown in the sidebar) to yfinance period codes.
PERIOD_OPTIONS: dict[str, str] = {
    "1 Month": "1mo",
    "3 Months": "3mo",
    "6 Months": "6mo",
    "1 Year": "1y",
    "5 Years": "5y",
}


def validate_ticker(symbol: str) -> bool:
    """Return *True* if *symbol* resolves to a valid security on Yahoo Finance.

    The check downloads a tiny slice of history; if nothing comes back the
    ticker is considered invalid.
    """
    try:
        ticker = yf.Ticker(symbol.strip().upper())
        hist = ticker.history(period="5d")
        return not hist.empty
    except Exception:
        return False


def fetch_stock_data(
    symbol: str,
    period: str = "1y",
) -> Tuple[Optional[pd.DataFrame], Optional[dict]]:
    """Download historical data and company metadata for *symbol*.

    Parameters
    ----------
    symbol : str
        Ticker symbol (e.g. ``"AAPL"``).
    period : str
        yfinance period string – one of ``"1mo"``, ``"3mo"``, ``"6mo"``,
        ``"1y"``, ``"5y"``.

    Returns
    -------
    (DataFrame | None, dict | None)
        A tuple of ``(historical_df, info_dict)``.  Both are ``None`` when
        the ticker is invalid or an API error occurs.
    """
    try:
        ticker = yf.Ticker(symbol.strip().upper())
        hist: pd.DataFrame = ticker.history(period=period)

        if hist.empty:
            return None, None

        # Flatten the multi-level index that yfinance sometimes returns.
        hist.index = hist.index.tz_localize(None)
        hist.reset_index(inplace=True)

        # Safely pull company info — yfinance can sometimes raise.
        try:
            info: dict = ticker.info
        except Exception:
            info = {}

        return hist, info

    except Exception:
        return None, None


def get_company_name(info: dict, symbol: str) -> str:
    """Extract a display-friendly company name from the info dict.

    Falls back to the raw ticker symbol when the metadata is unavailable.
    """
    return info.get("shortName") or info.get("longName") or symbol.upper()


def dataframe_to_csv(df: pd.DataFrame) -> bytes:
    """Serialize a DataFrame to CSV bytes — ready for a Streamlit download button."""
    return df.to_csv(index=False).encode("utf-8")
