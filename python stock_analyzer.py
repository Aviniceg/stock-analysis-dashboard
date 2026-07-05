"""
Stock Analyzer — single-file version
Run: python stock_analyzer.py
"""

import os
import numpy as np
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt

TRADING_DAYS = 252


def format_large_number(value):
    if value is None:
        return "N/A"
    value = float(value)
    for suffix, threshold in (("T", 1e12), ("B", 1e9), ("M", 1e6)):
        if abs(value) >= threshold:
            return f"{value / threshold:,.2f}{suffix}"
    return f"{value:,.2f}"


def format_number(value, decimals=2):
    if value is None:
        return "N/A"
    try:
        return f"{value:,.{decimals}f}"
    except (TypeError, ValueError):
        return str(value)


def print_section(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def get_price_history(ticker, period="1y"):
    df = yf.Ticker(ticker).history(period=period)
    if df is None or df.empty:
        raise ValueError(f"No price data found for '{ticker}'. Check the symbol (e.g. 'RELIANCE.NS' for NSE).")
    return df


def get_company_info(ticker):
    info = yf.Ticker(ticker).info or {}
    return {
        "name": info.get("longName") or info.get("shortName") or ticker,
        "sector": info.get("sector", "N/A"),
        "industry": info.get("industry", "N/A"),
        "currency": info.get("currency", "N/A"),
        "market_cap": info.get("marketCap"),
        "pe_ratio": info.get("trailingPE"),
        "forward_pe": info.get("forwardPE"),
        "eps": info.get("trailingEps"),
        "dividend_yield": info.get("dividendYield"),
        "week52_high": info.get("fiftyTwoWeekHigh"),
        "week52_low": info.get("fiftyTwoWeekLow"),
        "current_price": info.get("currentPrice") or info.get("regularMarketPrice"),
    }


def calculate_daily_returns(df):
    df = df.copy()
    df["Daily Return"] = df["Close"].pct_change()
    return df


def calculate_moving_averages(df, short_window=20, long_window=50):
    df = df.copy()
    df[f"MA{short_window}"] = df["Close"].rolling(short_window).mean()
    df[f"MA{long_window}"] = df["Close"].rolling(long_window).mean()
    return df


def calculate_volatility(df, window=20):
    df = df.copy()
    if "Daily Return" not in df.columns:
        df = calculate_daily_returns(df)
    col = f"Volatility {window}d (Annualized)"
    df[col] = df["Daily Return"].rolling(window).std() * np.sqrt(TRADING_DAYS)
    return df, col


def summary_stats(df):
    if "Daily Return" not in df.columns:
        df = calculate_daily_returns(df)
    returns = df["Daily Return"].dropna()
    return {
        "latest_close": float(df["Close"].iloc[-1]),
        "period_return_pct": float((df["Close"].iloc[-1] / df["Close"].iloc[0] - 1) * 100),
        "avg_daily_return_pct": float(returns.mean() * 100) if not returns.empty else float("nan"),
        "annualized_volatility_pct": float(returns.std() * np.sqrt(TRADING_DAYS) * 100) if not returns.empty else float("nan"),
        "max_close": float(df["Close"].max()),
        "min_close": float(df["Close"].min()),
    }


def generate_signal(df, short_window=20, long_window=50):
    short_col, long_col = f"MA{short_window}", f"MA{long_window}"
    valid = df.dropna(subset=[short_col, long_col])
    if len(valid) < 2:
        return "HOLD (Insufficient Data)", "Not enough history to compute both moving averages yet."

    latest, prev = valid.iloc[-1], valid.iloc[-2]
    short_now, long_now = latest[short_col], latest[long_col]
    short_prev, long_prev = prev[short_col], prev[long_col]

    if short_prev <= long_prev and short_now > long_now:
        return "BUY", f"Golden Cross: {short_window}-day MA just crossed above the {long_window}-day MA."
    if short_prev >= long_prev and short_now < long_now:
        return "SELL", f"Death Cross: {short_window}-day MA just crossed below the {long_window}-day MA."
    if short_now > long_now:
        return "HOLD (Bullish)", f"{short_window}-day MA remains above {long_window}-day MA — uptrend intact."
    return "HOLD (Bearish)", f"{short_window}-day MA remains below {long_window}-day MA — downtrend intact."


def plot_charts(df, ticker, short_window, long_window, vol_col, output_dir="output"):
    os.makedirs(output_dir, exist_ok=True)

    # Price + moving averages
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(df.index, df["Close"], label="Close Price", color="#1f77b4")
    ax.plot(df.index, df[f"MA{short_window}"], label=f"{short_window}-Day MA", color="#ff7f0e")
    ax.plot(df.index, df[f"MA{long_window}"], label=f"{long_window}-Day MA", color="#2ca02c")
    ax.set_title(f"{ticker} — Price & Moving Averages")
    ax.set_xlabel("Date"); ax.set_ylabel("Price"); ax.legend(); ax.grid(alpha=0.3)
    fig.tight_layout()
    price_path = os.path.join(output_dir, f"{ticker}_price_ma.png")
    fig.savefig(price_path, dpi=150)

    # Volatility
    fig2, ax2 = plt.subplots(figsize=(11, 3.5))
    ax2.plot(df.index, df[vol_col], color="#d62728")
    ax2.set_title(f"{ticker} — {vol_col}")
    ax2.set_xlabel("Date"); ax2.set_ylabel("Volatility"); ax2.grid(alpha=0.3)
    fig2.tight_layout()
    vol_path = os.path.join(output_dir, f"{ticker}_volatility.png")
    fig2.savefig(vol_path, dpi=150)

    # Return histogram
    fig3, ax3 = plt.subplots(figsize=(7, 4.5))
    ax3.hist((df["Daily Return"].dropna() * 100), bins=40, color="#9467bd", edgecolor="white")
    ax3.set_title(f"{ticker} — Distribution of Daily Returns")
    ax3.set_xlabel("Daily Return (%)"); ax3.set_ylabel("Frequency"); ax3.grid(alpha=0.3)
    fig3.tight_layout()
    hist_path = os.path.join(output_dir, f"{ticker}_returns_hist.png")
    fig3.savefig(hist_path, dpi=150)

    plt.close("all")
    return price_path, vol_path, hist_path


def run(ticker, period="1y", short_window=20, long_window=50):
    ticker = ticker.strip().upper()
    print(f"\nFetching data for '{ticker}' (period={period})...")

    df = get_price_history(ticker, period)
    df = calculate_daily_returns(df)
    df = calculate_moving_averages(df, short_window, long_window)
    df, vol_col = calculate_volatility(df, window=short_window)

    stats = summary_stats(df)
    signal, reason = generate_signal(df, short_window, long_window)

    print_section(f"{ticker} — Price & Risk Summary ({period})")
    print(f"Latest Close:            {format_number(stats['latest_close'])}")
    print(f"Period Return:           {format_number(stats['period_return_pct'])}%")
    print(f"Avg Daily Return:        {format_number(stats['avg_daily_return_pct'])}%")
    print(f"Annualized Volatility:   {format_number(stats['annualized_volatility_pct'])}%")
    print(f"Period High / Low:       {format_number(stats['max_close'])} / {format_number(stats['min_close'])}")

    print_section(f"{ticker} — Company Fundamentals")
    try:
        info = get_company_info(ticker)
        print(f"Name:            {info['name']}")
        print(f"Sector/Industry: {info['sector']} / {info['industry']}")
        print(f"Current Price:   {format_number(info['current_price'])}")
        print(f"Market Cap:      {format_large_number(info['market_cap'])}")
        print(f"P/E (Trailing):  {format_number(info['pe_ratio'])}")
        print(f"P/E (Forward):   {format_number(info['forward_pe'])}")
        print(f"EPS (Trailing):  {format_number(info['eps'])}")
        dy = info["dividend_yield"]
        print(f"Dividend Yield:  {format_number(dy * 100 if dy else None)}%")
        print(f"52-Week Range:   {format_number(info['week52_low'])} - {format_number(info['week52_high'])}")
    except Exception as exc:
        print(f"(Fundamentals unavailable: {exc})")

    print_section("Trading Signal (Moving-Average Crossover)")
    print(f"Signal: {signal}")
    print(f"Reason: {reason}")
    print("\nNote: Educational purposes only. This is NOT financial advice.")

    price_path, vol_path, hist_path = plot_charts(df, ticker, short_window, long_window, vol_col)
    print_section("Charts Saved")
    print(f"Price + Moving Averages: {price_path}")
    print(f"Rolling Volatility:      {vol_path}")
    print(f"Daily Return Histogram:  {hist_path}")


if __name__ == "__main__":
    user_ticker = input("Enter a stock ticker (e.g. AAPL, MSFT, RELIANCE.NS): ").strip()
    if user_ticker:
        run(user_ticker)
    else:
        print("No ticker entered.")