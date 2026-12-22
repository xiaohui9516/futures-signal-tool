"""CLI: python -m futures_signal --daily d.csv --hourly h.csv --quarter q.csv"""

import argparse
import csv
import sys

from .indicators import Bar
from .resonance import evaluate


def load_csv(path: str) -> list[Bar]:
    with open(path, newline="", encoding="utf-8") as f:
        return [
            Bar(r["date"], float(r["open"]), float(r["high"]),
                float(r["low"]), float(r["close"]))
            for r in csv.DictReader(f)
        ]


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="MACD+KDJ三周期共振信号（手动确认，不自动下单）")
    p.add_argument("--daily", required=True, help="日线CSV")
    p.add_argument("--hourly", required=True, help="60分钟CSV")
    p.add_argument("--quarter", required=True, help="15分钟CSV")
    args = p.parse_args(argv)

    sig = evaluate(load_csv(args.daily), load_csv(args.hourly), load_csv(args.quarter))
    label = {"long": "做多", "short": "做空", "none": "无信号"}[sig.direction]
    print(f"方向: {label}" + (" (三周期共振)" if sig.direction != "none" else ""))
    for r in sig.reasons:
        print(f"理由: {r}")
    if sig.invalidation:
        print(f"失效条件: {sig.invalidation}")
    print("提示: 仅为信号参考，请在交易软件中手动确认，不构成投资建议。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
