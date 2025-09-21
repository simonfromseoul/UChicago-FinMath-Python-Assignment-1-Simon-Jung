# engine.py
from __future__ import annotations

from typing import List, Tuple, Dict
from models import MarketDataPoint, Order, OrderError, ExecutionError
from strategies import Strategy, MovingAverageCrossover, Momentum

Signal = Tuple[str, str, int, float]  # (action, symbol, qty, price)


class Engine:
    def __init__(self, market_data: List[MarketDataPoint], cash: float = 100_000.0):
        # assume market_data already sorted by timestamp
        self._data = market_data
        self.portfolio: Dict[str, Dict[str, float]] = {
            "cash": cash,
            "positions": {},  # e.g., {"AAPL": {"quantity": 0, "avg_price": 0.0}}
        }
        self.equity_curve: List[Tuple] = []  # list of (timestamp, equity)
        self._last_price: Dict[str, float] = {}  # latest price per symbol for mark-to-market
        self._order_count = 0  # (optional) for sim failures

    def _get_strategy(self, name: str) -> Strategy:
        if name.lower() == "momentum":
            return Momentum(threshold=0.01, qty=10, cooldown=3)
        else:
            return MovingAverageCrossover(fast_window=3, slow_window=5, qty=10)

    def trading_on(self, symbol: str, strategy_name: str) -> None:
        strat = self._get_strategy(strategy_name)

        for tick in self._data:
            if tick.symbol != symbol:
                # still store last price for equity valuation
                self._last_price[tick.symbol] = tick.price
                self._mark_to_market(tick.timestamp)
                continue

            # 1) generate signals
            signals = strat.generate_signals(tick)  # List[Sig

            if signals != []:
                print(f'{signals[0][0]} signal detected... trying {signals[0][2]} {signals[0][0]} '
                      f'order at price {signals[0][3]}')

            # 2) for each signal -> Order -> validate -> execute
            for action, sym, qty, px in signals:
                try:
                    order = Order(symbol=sym, quantity=qty, price=px)
                    order.validate()
                    print(f'{qty} {sym} stocks {action} order at price {px} completed')
                except OrderError as e:
                    # skip bad orders but keep running
                    print(f"OrderError: {e}")
                    continue

                try:
                    self._execute(order, action)
                except ExecutionError as e:
                    # print(f"ExecutionError: {e}")
                    continue

            # keep latest price for equity valuation
            self._last_price[tick.symbol] = tick.price
            self._mark_to_market(tick.timestamp)

    # --- helpers ---

    def _execute(self, order: Order, action: str) -> None:
        """market execution that updates portfolio; raises sometimes to simulate failures."""
        # simulate a failure every 25th order
        self._order_count += 1
        if self._order_count % 25 == 0:
            raise ExecutionError("Simulated venue outage")

        positions = self.portfolio["positions"]
        pos = positions.setdefault(order.symbol, {"quantity": 0.0, "avg_price": 0.0})

        if action == "BUY":
            # update average price
            total_cost = pos["avg_price"] * pos["quantity"] + order.price * order.quantity
            new_qty = pos["quantity"] + order.quantity
            pos["avg_price"] = total_cost / new_qty if new_qty else 0.0
            pos["quantity"] = new_qty
            # cash outflow
            self.portfolio["cash"] -= order.price * order.quantity

        elif action == "SELL":
            sell_qty = min(order.quantity, pos["quantity"])
            pos["quantity"] -= sell_qty
            # realize proceeds
            self.portfolio["cash"] += order.price * sell_qty
            # if flat, reset avg
            if pos["quantity"] == 0:
                pos["avg_price"] = 0.0

        else:
            raise ExecutionError(f"Unknown action: {action}")

    def _mark_to_market(self, ts) -> None:
        equity = float(self.portfolio["cash"])
        for sym, state in self.portfolio["positions"].items():
            qty = state["quantity"]
            px = self._last_price.get(sym)
            if px is not None:
                equity += qty * px
        self.equity_curve.append((ts, equity))