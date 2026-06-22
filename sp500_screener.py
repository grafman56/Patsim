#!/usr/bin/env python3
"""
S&P 500 Technical Screener
===========================
Fetches daily and hourly OHLCV data for all S&P 500 constituents,
computes technical indicators, and flags potential entry candidates
using a proprietary proprietary signal detection model.

Author: Paul Eitel IV (grafman56)
"""

import sys
import subprocess


def install_requirements(req_file="requirements.txt"):
    """Auto-install any missing packages listed in requirements.txt."""
    try:
        lines = open(req_file).read().splitlines()
    except FileNotFoundError:
        print(f"⚠️  {req_file} not found – skipping auto-install.")
        return

    reqs = [l.strip() for l in lines if l.strip() and not l.strip().startswith("#")]
    missing = []
    for req in reqs:
        pkg = req.split("==")[0]
        try:
            __import__(pkg)
        except ImportError:
            missing.append(req)

    if missing:
        print(f"Installing missing packages: {missing}")
        subprocess.check_call([sys.executable, "-m", "pip", "install", *missing])

install_requirements()


import os
import glob
from datetime import datetime, timedelta

import numpy as np
if not hasattr(np, "NaN"):
    np.NaN = np.nan  # pandas_ta compatibility shim

import pandas as pd
from yahooquery import Ticker
import pandas_ta as ta


# ─── CONFIG ───────────────────────────────────────────────────────────────────

DATA_DIR       = "stock_data"
HOUR_DATA_DIR  = "stock_data_hourly"
RSI_LENGTH     = 14
FAST_MA        = 50
SLOW_MA        = 200
WINDOW         = 40
SP500_URL      = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"

# Proprietary pattern parameters — redacted.
# These drive the signal detection rank-sequence detection logic below.
PATSIM_LOW    = [...]   # Proprietary low-series pattern sequence
PATSIM_RSI    = [...]   # Proprietary RSI-series pattern sequence
RSI_DIV_SENSE = None    # Proprietary divergence sensitivity scalar


# ─── HELPERS ──────────────────────────────────────────────────────────────────

def ensure_dirs():
    """Ensure output data directories exist."""
    os.makedirs(DATA_DIR,      exist_ok=True)
    os.makedirs(HOUR_DATA_DIR, exist_ok=True)


def clear_folder(path):
    """Remove all files in the given folder before a fresh run."""
    for f in glob.glob(os.path.join(path, "*")):
        try:
            os.remove(f)
        except OSError:
            pass


def get_sp500_tickers() -> list:
    """Fetch current S&P 500 ticker symbols from Wikipedia."""
    df = pd.read_html(SP500_URL, header=0)[0]
    return df['Symbol'].str.replace('.', '-', regex=False).tolist()


def simulate_pattern(series: pd.Series, pattern: list, window: int) -> np.ndarray:
    """
    Scans a price or indicator series for a proprietary rank-sequence pattern
    within a rolling window.

    The detection algorithm identifies specific ordinal relationships between
    values in a subsequence — a technique derived from signal analysis.
    Implementation is proprietary and not included in this public release.

    Args:
        series:  A pandas Series of price or indicator values.
        pattern: An ordered rank sequence defining the pattern signature.
        window:  The lookback window size for the rolling scan.

    Returns:
        A binary numpy array (1 = pattern detected at that index, 0 = not).
    """
    raise NotImplementedError(
        "Pattern detection logic is proprietary. "
        "Contact the author for licensing or collaboration inquiries."
    )


def compute_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute technical indicators and entry/trend signals on OHLCV data.

    Standard indicators (RSI, SMA, Fibonacci retracement) are computed openly.
    The Entry signal depends on the proprietary proprietary signal detection layer
    via simulate_pattern() and is therefore non-functional in this public release.
    """
    # Normalize column names from yahooquery lowercase output
    df = df.rename(columns={
        'open': 'Open', 'high': 'High', 'low': 'Low',
        'close': 'Close', 'volume': 'Volume'
    })

    # ── Standard indicators ────────────────────────────────────────────────────
    df['RSI']   = ta.rsi(df['Close'], length=RSI_LENGTH)
    df['50MA']  = ta.sma(df['Close'], length=FAST_MA)
    df['200MA'] = ta.sma(df['Close'], length=SLOW_MA)

    # ── Fibonacci retracement distance ────────────────────────────────────────
    # Measures proximity to the 61.8% retracement level over the full price range.
    maxp, minp = df['Close'].max(), df['Close'].min()
    diff        = maxp - minp
    third_lvl   = maxp - diff * 0.618
    df['fromLevel'] = np.abs(
        100 * ((third_lvl - df['Close']) / ((third_lvl + df['Close']) / 2))
    )

    # ── Trend filter (Minervini-style) ────────────────────────────────────────
    # True when price structure is in a confirmed Stage 2 uptrend.
    df['Minervi'] = df['50MA'] > df['200MA']

    # ── Proprietary proprietary signals ──────────────────────────────────────
    # simulate_pattern() is redacted in this public release.
    # In the full implementation, PriceSim and RSISim detect specific rank-order
    # sequences in the low and RSI series respectively, and their divergence
    # relative to RSI_DIV_SENSE produces the Entry flag.
    df['PriceSim'] = simulate_pattern(df['Low'], PATSIM_LOW, WINDOW)
    df['RSISim']   = simulate_pattern(df['RSI'], PATSIM_RSI, WINDOW)
    df['Entry']    = df['PriceSim'] < (df['RSISim'] * RSI_DIV_SENSE)

    return df


def fetch_and_save(ticker: str, start: datetime, end: datetime, interval: str, out_dir: str):
    """Fetch OHLCV data via yahooquery, compute indicators, and save to CSV."""
    t  = Ticker(ticker)
    df = t.history(
        start=start.strftime('%Y-%m-%d'),
        end=end.strftime('%Y-%m-%d'),
        interval=interval
    )
    if df.empty:
        print(f"  ↳ {ticker}: no '{interval}' data available")
        return
    df = compute_indicators(df)
    df.to_csv(os.path.join(out_dir, f"{ticker}.csv"))


def main():
    ensure_dirs()
    clear_folder(DATA_DIR)
    clear_folder(HOUR_DATA_DIR)

    end        = datetime.now()
    start      = end - timedelta(days=365)       # 1-year daily lookback
    hour_start = end - timedelta(days=60)         # 60-day hourly lookback

    tickers = get_sp500_tickers()
    print(f"Processing {len(tickers)} S&P 500 tickers...")

    for ticker in tickers:
        try:
            fetch_and_save(ticker, start,      end, '1d', DATA_DIR)
            fetch_and_save(ticker, hour_start, end, '1h', HOUR_DATA_DIR)
        except Exception as e:
            print(f"  ↳ {ticker}: FAILED — {e}")


if __name__ == '__main__':
    main()
