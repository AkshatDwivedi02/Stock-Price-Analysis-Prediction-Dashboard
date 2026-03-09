"""
analysis.py
───────────
Rule-based AI Market Insight generator.

Analyses recent price action, moving-average crossover signals, and
volatility to produce a short, human-readable summary paragraph — no
external LLM required.
"""

from __future__ import annotations

import pandas as pd


def _trend_direction(df: pd.DataFrame, lookback: int = 10) -> str:
    """Determine whether the stock is trending *up*, *down*, or *sideways*
    over the last *lookback* trading days.
    """
    recent = df["Close"].tail(lookback)
    change_pct = ((recent.iloc[-1] - recent.iloc[0]) / recent.iloc[0]) * 100

    if change_pct > 2:
        return "upward"
    elif change_pct < -2:
        return "downward"
    return "sideways"


def _ma_crossover_signal(df: pd.DataFrame) -> str:
    """Detect the most recent SMA-20 / SMA-50 crossover event.

    Returns one of:
        ``"bullish_cross"`` — SMA-20 crossed *above* SMA-50 recently.
        ``"bearish_cross"`` — SMA-20 crossed *below* SMA-50 recently.
        ``"above"``        — SMA-20 is above SMA-50, no recent cross.
        ``"below"``        — SMA-20 is below SMA-50, no recent cross.
        ``"neutral"``      — Not enough data to determine.
    """
    if "SMA_20" not in df.columns or "SMA_50" not in df.columns:
        return "neutral"

    valid = df.dropna(subset=["SMA_20", "SMA_50"])
    if len(valid) < 2:
        return "neutral"

    last = valid.iloc[-1]
    prev = valid.iloc[-2]

    sma20_now, sma50_now = last["SMA_20"], last["SMA_50"]
    sma20_prev, sma50_prev = prev["SMA_20"], prev["SMA_50"]

    # A crossover just happened when the relative position flipped.
    if sma20_prev <= sma50_prev and sma20_now > sma50_now:
        return "bullish_cross"
    if sma20_prev >= sma50_prev and sma20_now < sma50_now:
        return "bearish_cross"

    return "above" if sma20_now > sma50_now else "below"


def _rsi_commentary(df: pd.DataFrame) -> str:
    """Generate a short RSI interpretation sentence."""
    if "RSI" not in df.columns:
        return ""
    rsi_val = df["RSI"].dropna().iloc[-1] if not df["RSI"].dropna().empty else None
    if rsi_val is None:
        return ""
    rsi_val = round(rsi_val, 1)
    if rsi_val >= 70:
        return f"The RSI is at {rsi_val}, suggesting the stock may be **overbought** and could face a pullback."
    elif rsi_val <= 30:
        return f"The RSI is at {rsi_val}, suggesting the stock may be **oversold** and could be due for a rebound."
    else:
        return f"The RSI is at {rsi_val}, indicating **neutral** momentum — neither overbought nor oversold."


def generate_ai_summary(
    df: pd.DataFrame,
    volatility_info: dict,
    company_name: str = "The stock",
) -> str:
    """Produce a multi-sentence market insight paragraph.

    Parameters
    ----------
    df : DataFrame
        Historical data **with** indicator columns already attached
        (``SMA_20``, ``SMA_50``, ``RSI``).
    volatility_info : dict
        Output of :func:`indicators.calculate_volatility`.
    company_name : str
        Human-readable security name used in the summary text.

    Returns
    -------
    str  —  Markdown-formatted analysis paragraph.
    """
    sentences: list[str] = []

    # 1. Price trend
    trend = _trend_direction(df)
    trend_map = {
        "upward": f"📈 **{company_name}** has been trending **upward** over the most recent trading sessions, showing positive price momentum.",
        "downward": f"📉 **{company_name}** has been trending **downward** recently, indicating selling pressure in the market.",
        "sideways": f"↔️ **{company_name}** has been trading **sideways** recently, reflecting market indecision.",
    }
    sentences.append(trend_map[trend])

    # 2. Moving-average crossover
    signal = _ma_crossover_signal(df)
    ma_map = {
        "bullish_cross": "The 20-day moving average has just crossed **above** the 50-day average — a classic **bullish crossover signal** (Golden Cross) that often precedes further upside.",
        "bearish_cross": "The 20-day moving average has just crossed **below** the 50-day average — a **bearish crossover signal** (Death Cross) that may indicate further downside risk.",
        "above": "The 20-day moving average remains **above** the 50-day average, reinforcing the current bullish structure.",
        "below": "The 20-day moving average sits **below** the 50-day average, suggesting bearish sentiment persists.",
        "neutral": "There is not enough moving-average data to determine a crossover signal at this time.",
    }
    sentences.append(ma_map[signal])

    # 3. Volatility
    vol_pct = volatility_info["volatility_pct"]
    interp = volatility_info["interpretation"].lower()
    sentences.append(
        f"Annualised volatility stands at **{vol_pct}%** ({interp}), "
        + {
            "low": "indicating relatively stable and predictable price movement.",
            "moderate": "suggesting typical market fluctuations without extreme swings.",
            "high": "pointing to significant price swings — traders should exercise caution.",
        }[interp]
    )

    # 4. RSI
    rsi_comment = _rsi_commentary(df)
    if rsi_comment:
        sentences.append(rsi_comment)

    return "\n\n".join(sentences)
