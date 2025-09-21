Loads a CSV of market data, runs a strategy, simulates orders, prints a summary, and writes a small performance report. This code can handle more than one symbols though the assignment contains only APPL.

## Files
- `models.py` – `MarketDataPoint` (frozen), `Order`, errors
- `data_loader.py` – `load_market_data(path)`
- `strategies.py` – `Strategy` (ABC), `MovingAverageCrossover`, `Momentum`
- `engine.py` – runs the backtest, tracks portfolio & equity
- `reporting.py` – computes metrics, writes `performance.md`
- `main.py` – glue: load → run → print → report

## CSV Format
Header **must** be:
timestamp,symbol,price \
Example:
2024-01-02T09:30:00,AAPL,187.42

## Quick Start
1) Set your CSV path and options in `main.py`:
   ```python
   CSV_PATH = "market_data.csv"
   STRATEGY = "Momentum"  # or "MovingAverageCrossover" (submitted result is Momentum)
   START_CASH = 100_000.0
   SYMBOL = ""            # leave "" to auto-pick first symbol (APPL)
   REPORT_PATH = "performance.md"
2) Run:
python main.py
3) Output: Console summary: start/end equity, total return, Sharpe, max drawdown performance.md written to the project folder
