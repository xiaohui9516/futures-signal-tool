import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from futures_signal import Bar, evaluate, kdj, macd


def bars(closes):
    return [Bar(f"2026-01-{i+1:02d}", c, c + 5, c - 5, c)
            for i, c in enumerate(closes)]


def test_macd_uptrend_positive():
    dif, dea, _ = macd(bars([100 + i * 2 for i in range(60)]))
    assert dif[-1] > 0 and dif[-1] > dea[-1]


def test_kdj_bounds():
    k, d, j = kdj(bars([100 + (i % 7) for i in range(60)]))
    assert all(0 <= x <= 100 for x in k + d)


def test_no_signal_when_timeframes_disagree():
    up = bars([100 + i * 2 for i in range(60)])
    down = bars([220 - i * 2 for i in range(60)])
    assert evaluate(up, down, up).direction == "none"


def test_insufficient_data():
    few = bars([100] * 10)
    assert evaluate(few, few, few).direction == "none"
