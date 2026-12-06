# Stock Chart Lab

An open-source Python dashboard for exploring stock price charts, technical indicators and a reproducible moving-average strategy simulation. Built for students, traders and developers interested in learning how financial chart analysis works.

## Features

- Interactive candlestick charts with zoom, pan, OHLC prices and volume.
- Customizable fast/slow simple moving averages and 20-day EMA.
- Wilder RSI (14), MACD (12, 26, 9), Bollinger bands (20, 2), prior 20-bar support/resistance and annualized volatility.
- Long/cash moving-average backtest with next-open execution, adjustable transaction costs, entry/exit markers and an indexed buy-and-hold benchmark.
- Total return, maximum drawdown and annualized historical Sharpe ratio (zero risk-free rate).
- Offline synthetic demo (no account, API key or network required after installation), optional Yahoo Finance history for personal use, and user-provided OHLCV CSV input.
- Export your own CSV data or fictional demo analytics. Yahoo data export is disabled in the app.
- Automated unit tests and GitHub Actions workflow.

## Quick start

Use Python 3.11 (recommended). Open a terminal in the extracted project folder:

```bash
python -m venv .venv
```

Activate the environment on macOS/Linux:

```bash
source .venv/bin/activate
```

Or Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Then install and run:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If your computer uses `python3` instead of `python`, substitute that command. Open the local address printed in your terminal (normally `http://localhost:8501`). The dashboard starts with fictional data. To inspect a stock, select Yahoo Finance and enter a ticker, such as AAPL, NVDA, MSFT, V, COST or GOOG. For your own data, select Upload CSV. No broker account is needed.

## CSV format

Use one symbol per file, one observation per trading day and consistent price adjustment conventions. The date column must contain unique dates, and prices must be positive, with consistent high/low values. Volume cannot be negative.

```csv
Date,Open,High,Low,Close,Volume
2025-01-02,100,103,99,102,1000000
2025-01-03,102,104,101,103,1200000
```

These two rows illustrate the format only. The dashboard requires more rows than the selected slow SMA. A longer sample can be downloaded from the offline demo.

## What the model measures

| Feature | Definition |
|---|---|
| SMA | Arithmetic average of closing prices over the selected number of bars |
| EMA | Exponential moving average, span 20, recursively initialized at the first close |
| RSI | Wilder's 14-period smoothing, initialized by the first 14 changes; flat prices return 50 |
| MACD | EMA(12) minus EMA(26); signal = EMA(9) of MACD; histogram = difference |
| Bollinger bands | 20-bar average plus/minus two population standard deviations |
| Support/resistance | Lowest low and highest high over the previous 20 bars, excluding the current bar |
| Volatility | 20 daily returns' sample standard deviation multiplied by sqrt(252) |

### Backtest methodology

The illustrative strategy holds a long position when the fast SMA exceeds the slow SMA and otherwise holds cash. Both averages must have sufficient history. The signal is computed at each bar's close and the position is changed at the following bar's open, not at the signal-generating close. Returns are measured open-to-open on the prior position, then estimated costs are deducted on the new position change. Ten basis points equals 0.10% per side. The first open is the common starting point, including the warm-up interval; the last open is the final valuation. No final liquidation is imposed. The benchmark holds from the first open without fees. Drawdown measures the largest percentage drop from an earlier equity peak; Sharpe uses daily equity returns, zero risk-free rate and 252 sessions per year. The model has no look-ahead in indicator calculation or signal execution, but historical evaluation is not evidence of future profitability.

Important limitations: no tax, leverage, cash interest, market impact or separate bid/ask spread. The fee input is a simplified proxy for trading friction; real execution differs. Adjusted historical prices are not actual executable quotes and may be revised by the provider. The latest bar can be incomplete. Selecting parameters after seeing the results introduces overfitting; use out-of-sample validation before making any inference. Single-stock analysis is subject to selection and survivorship bias. No real-time feed, forecasts or trading automation are included.

## Data and licensing

The code is licensed under MIT (see LICENSE). Replace the copyright holder with your own name before publication if appropriate. No third-party price history is bundled. The synthetic demo is fictional.

Yahoo Finance is an optional external source via [yfinance](https://github.com/ranaroussi/yfinance), which documents personal-use restrictions. Access is not guaranteed, and data may be delayed or rate-limited. Do not assume that the software's MIT license grants rights to third-party market data. For a public hosted dashboard or commercial use, disable the Yahoo integration or obtain appropriate data permissions. Only upload data you are allowed to process and share. CSV files are processed by the Streamlit server; run locally for private data.

## Development

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

```text
stock-chart-lab/
├── app.py                  # Streamlit user interface and optional data download
├── analysis.py             # Data validation, indicators and backtest
├── charts.py               # Plotly charts
├── requirements.txt        # Application dependencies
├── requirements-dev.txt    # Testing dependencies
├── tests/test_analysis.py  # Unit tests
├── .github/workflows/tests.yml
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

References: [yfinance download API](https://ranaroussi.github.io/yfinance/reference/api/yfinance.download.html), [Plotly candlestick charts](https://plotly.com/python/candlestick-charts/), [Streamlit documentation](https://docs.streamlit.io/).

## Contributions

Issues and pull requests are welcome. Potential improvements include multi-symbol comparison, walk-forward analysis, additional indicators, accessibility improvements and integrations with properly licensed data providers. See CONTRIBUTING.md.

**Disclaimer:** Educational and research software only. Not investment advice. Technical indicators do not reliably predict future prices. Trading involves risk, including loss of capital. No guarantee of correctness or performance is provided.
