"""Three-timeframe resonance: daily sets direction, 60m confirms trend,
15m KDJ cross triggers. Disagreement between timeframes means no signal."""

from dataclasses import dataclass, field

from .indicators import Bar, kdj, macd


@dataclass
class Signal:
    direction: str  # "long" | "short" | "none"
    reasons: list[str] = field(default_factory=list)
    invalidation: str = ""


def _macd_state(bars: list[Bar]) -> str:
    dif, dea, _ = macd(bars)
    if dif[-1] > 0 and dif[-1] > dea[-1]:
        return "bullish"
    if dif[-1] < 0 and dif[-1] < dea[-1]:
        return "bearish"
    return "neutral"


def _kdj_cross(bars: list[Bar]) -> str:
    k, d, _ = kdj(bars)
    if len(k) < 2:
        return "none"
    if k[-2] <= d[-2] and k[-1] > d[-1] and d[-1] < 35:
        return "golden_oversold"
    if k[-2] >= d[-2] and k[-1] < d[-1] and d[-1] > 65:
        return "death_overbought"
    return "none"


def evaluate(daily: list[Bar], hourly: list[Bar], quarter: list[Bar]) -> Signal:
    if min(len(daily), len(hourly), len(quarter)) < 35:
        return Signal("none", ["数据不足35根K线，指标不可靠"])

    d_state, h_state = _macd_state(daily), _macd_state(hourly)
    cross = _kdj_cross(quarter)

    if d_state == "bullish" and h_state == "bullish" and cross == "golden_oversold":
        return Signal(
            "long",
            ["日线MACD零轴上方且DIF>DEA", "60分钟MACD同向", "15分钟KDJ超卖区金叉"],
            "日线MACD跌回零轴下方，或60分钟MACD死叉，则多头判断失效",
        )
    if d_state == "bearish" and h_state == "bearish" and cross == "death_overbought":
        return Signal(
            "short",
            ["日线MACD零轴下方且DIF<DEA", "60分钟MACD同向", "15分钟KDJ超买区死叉"],
            "日线MACD升回零轴上方，或60分钟MACD金叉，则空头判断失效",
        )
    return Signal(
        "none",
        [f"三周期未共振（日线:{d_state} 60分钟:{h_state} 15分钟KDJ:{cross}），不逆势"],
    )
