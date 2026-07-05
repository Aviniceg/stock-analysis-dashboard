# Stock Analysis Dashboard

A Python-based stock analysis tool that retrieves real-time market data, calculates key financial metrics, generates technical indicators, and visualizes stock performance using professional charts.

This project was built to strengthen my Python, financial analysis, and data visualization skills while learning how quantitative tools are used in investment research.

---

## Features

* Retrieve historical stock price data using Yahoo Finance
* Analyze stocks from multiple exchanges (e.g. AAPL, MSFT, RELIANCE.NS)
* Calculate:

  * Daily returns
  * Annualized volatility
  * Period return
  * Highest and lowest closing prices
* Compute technical indicators:

  * 20-Day Moving Average
  * 50-Day Moving Average
* Generate a simple trading signal based on Moving Average Crossovers:

  * Buy (Golden Cross)
  * Sell (Death Cross)
  * Hold (Bullish/Bearish)
* Display company fundamentals:

  * Company name
  * Sector
  * Industry
  * Current price
  * Market capitalization
  * Trailing and Forward P/E Ratio
  * Earnings Per Share (EPS)
  * Dividend Yield
  * 52-week High and Low
* Automatically generate charts:

  * Stock Price with Moving Averages
  * Rolling Annualized Volatility
  * Distribution of Daily Returns

---

## Technologies Used

* Python
* Pandas
* NumPy
* Matplotlib
* yfinance

---

## Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/stock-analysis-dashboard.git
```

Move into the project directory:

```bash
cd stock-analysis-dashboard
```

Install the required packages:

```bash
pip install pandas numpy matplotlib yfinance
```

---

## Running the Program

Run:

```bash
python Python_stock_analyzer.py
```

Enter a ticker symbol when prompted.

Example:

```text
Enter a stock ticker:
AAPL
```

You can also analyze stocks such as:

* MSFT
* NVDA
* TSLA
* GOOGL
* AMZN
* RELIANCE.NS
* TCS.NS

---

## Output

The program displays:

* Stock performance summary
* Risk metrics
* Company fundamentals
* Moving Average trading signal

It also saves three charts inside the `output/` folder:

* Price with Moving Averages
* Rolling Volatility
* Daily Return Distribution

---

## Project Structure

```text
stock-analysis-dashboard/
│
├── Python_stock_analyzer.py
├── README.md
├── LICENSE
├── .gitignore
└── output/
    ├── ticker_price_ma.png
    ├── ticker_volatility.png
    └── ticker_returns_hist.png
```

---

## Learning Objectives

This project helped me practice:

* Working with financial APIs
* Financial data analysis
* Time-series analysis
* Technical analysis concepts
* Data visualization
* Python programming
* Building portfolio-ready software projects

---

## Future Improvements

Planned enhancements include:

* Interactive dashboard using Streamlit
* Candlestick charts
* RSI indicator
* MACD indicator
* Bollinger Bands
* Sharpe Ratio
* Portfolio analysis
* Stock comparison tool
* Financial statement analysis
* Export results to CSV or Excel

---

## Disclaimer

This project is intended for educational purposes only and should not be considered financial or investment advice.

---

## License

This project is licensed under the MIT License.

