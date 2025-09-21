# strategies.py
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List, Tuple, Dict
from models import MarketDataPoint

Signal = Tuple[str, str, int, float]  # (action, symbol, qty, price)


class Strategy(ABC):
    @abstractmethod
    def generate_signals(self, tick: MarketDataPoint) -> List[Signal]:
        """Return list of (action, symbol, qty, price) for this tick."""
        pass


class MovingAverageCrossover(Strategy):
    """
    MA crossover:
    - Keep last N prices per symbol.
    - When fast MA crosses above slow MA -> BUY fixed qty
    - When fast MA crosses below slow MA -> SELL fixed qty
    """

    def __init__(self, fast_window: int = 3, slow_window: int = 5, qty: int = 10):
        if fast_window <= 0 or slow_window <= 0 or fast_window >= slow_window:
            raise ValueError("Use 0 < fast_window < slow_window")
        self._fast_w = fast_window
        self._slow_w = slow_window
        self._qty = qty
        # Private buffers: per-symbol rolling prices and last MA relationship
        self._prices: Dict[str, List[float]] = {}
        self._last_side: Dict[str, str] = {}  # "above", "below", or "flat"

    def _ma(self, xs: List[float]) -> float:
        return sum(xs) / len(xs)

    def generate_signals(self, tick: MarketDataPoint) -> List[Signal]:
        sym = tick.symbol
        price = tick.price
        buf = self._prices.setdefault(sym, [])
        buf.append(price)
        # keep only slow_window values (enough to compute both MAs)
        if len(buf) > self._slow_w:
            buf.pop(0)

        # Need enough history
        if len(buf) < self._slow_w:
            return []

        fast_ma = self._ma(buf[-self._fast_w:])
        slow_ma = self._ma(buf)

        # Determine current side
        if fast_ma > slow_ma:
            side = "above"
        elif fast_ma < slow_ma:
            side = "below"
        else:
            side = "flat"

        prev = self._last_side.get(sym)
        self._last_side[sym] = side

        # No previous state → no signal yet
        if prev is None or prev == side or side == "flat":
            return []

        # Crossovers
        if prev == "below" and side == "above":
            return [("BUY", sym, self._qty, price)]
        if prev == "above" and side == "below":
            return [("SELL", sym, self._qty, price)]
        return []


class Momentum(Strategy):
    def __init__(self, threshold: float = 0.01, qty: int = 10, cooldown: int = 3):
        if threshold <= 0:
            raise ValueError("threshold must be > 0")
        self._th = threshold
        self._qty = qty
        self._cooldown = cooldown
        self._last_price: Dict[str, float] = {}
        self._since_last_signal: Dict[str, int] = {}

    def generate_signals(self, tick: MarketDataPoint) -> List[Signal]:
        sym, price = tick.symbol, tick.price
        signals: List[Signal] = []

        last = self._last_price.get(sym)
        cool = self._since_last_signal.get(sym, self._cooldown + 1)  # start “ready”

        if last is not None and cool >= self._cooldown:
            rel = (price - last) / last
            if rel >= self._th:
                signals.append(("BUY", sym, self._qty, price))
                cool = 0  # reset cooldown on signal
            elif rel <= -self._th:
                signals.append(("SELL", sym, self._qty, price))
                cool = 0  # reset cooldown on signal

        # state updates
        self._last_price[sym] = price
        if not signals:
            # no signal -> tick the cooldown up to the cap
            cool = min(self._cooldown, cool + 1)
        self._since_last_signal[sym] = cool

        return signals



