"""Pure-Python MACD and KDJ. No third-party dependencies."""

from dataclasses import dataclass


@dataclass
class Bar:
    date: str
    open: float
    high: float
    low: float
    close: float


def _ema(values: list[float], period: int) -> list[float]:
    if not values:
        return []
    k = 2 / (period + 1)
    out = [values[0]]
    for v in values[1:]:
        out.append(v * k + out[-1] * (1 - k))
    return out


def macd(bars: list[Bar], fast: int = 12, slow: int = 26, signal: int = 9):
    """Return (dif, dea, histogram) series aligned with bars."""
    closes = [b.close for b in bars]
    ema_fast = _ema(closes, fast)
    ema_slow = _ema(closes, slow)
    dif = [f - s for f, s in zip(ema_fast, ema_slow)]
    dea = _ema(dif, signal)
    hist = [(d - e) * 2 for d, e in zip(dif, dea)]
    return dif, dea, hist


def kdj(bars: list[Bar], n: int = 9, m1: int = 3, m2: int = 3):
    """Return (k, d, j) series aligned with bars."""
    k_out, d_out, j_out = [], [], []
    k_prev = d_prev = 50.0
    for i, bar in enumerate(bars):
        window = bars[max(0, i - n + 1): i + 1]
        hh = max(b.high for b in window)
        ll = min(b.low for b in window)
        rsv = 50.0 if hh == ll else (bar.close - ll) / (hh - ll) * 100
        k_prev = (rsv + (m1 - 1) * k_prev) / m1
        d_prev = (k_prev + (m2 - 1) * d_prev) / m2
        k_out.append(k_prev)
        d_out.append(d_prev)
        j_out.append(3 * k_prev - 2 * d_prev)
    return k_out, d_out, j_out
