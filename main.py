# main.py (simple, prints results AND writes the markdown report)

from data_loader import load_market_data
from engine import Engine
from reporting import compute_metrics, write_markdown_report

CSV_PATH = "/Users/simonjung/PycharmProjects/pythonProject/FinMath Python Assignment 1/market_data.csv"
STRATEGY = "Momentum"  # or "MovingAverageCrossover"
START_CASH = 100_000.0
SYMBOL = ""            # leave empty to auto-pick first symbol in CSV (in our case APPL)
REPORT_PATH = "performance.md"

def main():
    # 1) Load data
    data = load_market_data(CSV_PATH)
    if not data:
        print("No data loaded. Check CSV path/contents.")
        return

    # 2) Choose symbol if not provided
    symbol = SYMBOL or data[0].symbol
    if not SYMBOL:
        print(f"[info] Using first symbol from CSV: {symbol}")

    # 3) Run engine
    eng = Engine(market_data=data, cash=START_CASH)
    eng.trading_on(symbol=symbol, strategy_name=STRATEGY)

    # 4) Compute metrics and PRINT to console
    mets = compute_metrics(eng.equity_curve)
    print("\n=== Backtest Summary ===")
    print(f"Strategy:       {STRATEGY}")
    print(f"Symbol:         {symbol}")
    print(f"Start Equity:   {mets['start_equity']:.2f}")
    print(f"End Equity:     {mets['end_equity']:.2f}")
    print(f"Total Return:   {mets['total_return']*100:.2f}%")
    print(f"Sharpe Ratio:   {mets['sharpe']:.4f}")
    print(f"Max Drawdown:   {mets['max_drawdown']*100:.2f}%")
    print(f"Periods:        {mets['periods']}")

    # 5) Write markdown report
    try:
        write_markdown_report(REPORT_PATH, eng.equity_curve)
        print(f"\nWrote report to: {REPORT_PATH}")
    except Exception as e:
        print(f"[warn] Could not write report: {e}")

if __name__ == "__main__":
    main()
