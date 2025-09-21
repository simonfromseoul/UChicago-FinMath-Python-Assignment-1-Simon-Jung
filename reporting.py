from __future__ import annotations
from typing import List, Tuple, Dict
from math import sqrt
from statistics import mean, pstdev
from datetime import datetime

EquityPoint = Tuple[datetime, float]  # (timestamp, equity)


def periodic_returns(equity: List[EquityPoint]) -> List[Tuple[datetime, float]]:
    # profit and loss per transaction
    if len(equity) < 2:
        return []
    out: List[Tuple[datetime, float]] = [] # 'out' is a list of (datetime, returns)
    for i in range(1, len(equity)):
        ts, et = equity[i]
        _, ep = equity[i - 1]
        r = 0.0 if ep == 0 else (et / ep - 1.0) # to avoid division by 0 error
        out.append((ts, r))
    return out


def total_return(equity: List[EquityPoint]) -> float:
    # EquityPoint: (timestamp, equity)
    if not equity:
        return 0.0
    start = equity[0][1] # start equity
    end = equity[-1][1]  # end equity
    return 0.0 if start == 0 else (end / start - 1.0)


def sharpe_ratio(returns: List[Tuple[datetime, float]], periods_per_year: float = 252.0) -> float:
    # we assume 252 trading days per year
    if len(returns) < 2:
        return 0.0
    rs = [r for _, r in returns]
    sd = pstdev(rs)
    if sd == 0:
        return 0.0
    return mean(rs) / sd * sqrt(periods_per_year)


def max_drawdown(equity: List[EquityPoint]) -> float:
    if not equity:
        return 0.0
    peak = equity[0][1]
    worst = 0.0
    for _, e in equity:
        if e > peak:
            peak = e
        if peak > 0: # compute draw down (current price - peak) / peak
            dd = (e - peak) / peak
            if dd < worst:
                worst = dd
    return worst


def compute_metrics(equity: List[EquityPoint]) -> Dict[str, float]:
    '''Wrapping function for all metrics'''
    rets = periodic_returns(equity)
    return {
        "periods": len(rets),
        "total_return": total_return(equity),
        "sharpe": sharpe_ratio(rets),
        "max_drawdown": max_drawdown(equity),
        "start_equity": equity[0][1] if equity else 0.0,
        "end_equity": equity[-1][1] if equity else 0.0,
    }


def write_markdown_report(path: str, equity: List[EquityPoint]) -> None:
    mets = compute_metrics(equity)
    rets = periodic_returns(equity)

    def _pct(x: float) -> str:
        return f"{x*100:.2f}%"

    lines: list[str] = []
    lines.append("# Performance Report\n")
    lines.append("## Summary Metrics")
    lines.append("| Metric | Value |")
    lines.append("|---|---:|")
    lines.append(f"| Periods | {mets['periods']} |")
    lines.append(f"| Total Return | {_pct(mets['total_return'])} |")
    lines.append(f"| Sharpe Ratio | {mets['sharpe']:.4f} |")
    lines.append(f"| Max Drawdown | {_pct(mets['max_drawdown'])} |")
    lines.append(f"| Start Equity | {mets['start_equity']:.2f} |")
    lines.append(f"| End Equity | {mets['end_equity']:.2f} |")
    lines.append("")
    if rets:
        lines.append("## First 5 Periodic Returns")
        lines.append("| Timestamp | Return |")
        lines.append("|---|---:|")
        for ts, r in rets[:5]:
            lines.append(f"| {ts.isoformat()} | {_pct(r)} |")
        lines.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
