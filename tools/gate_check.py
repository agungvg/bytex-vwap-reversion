#!/usr/bin/env python3
"""Gate check for the BYTEX VWAP mean-reversion strategy (agungvg-vwap-reversion).

Mirrors the entry logic of strategy/strategy.json exactly:
  stretched : stretch below VWAP (%)  >  deviationPct (default 0.35)
  ranging   : ADX(14)                 <  adxMax       (default 25)
  oversold  : RSI(14)                 <  rsiMax       (default 35)
All three on the same bar -> BUY (market, only when flat); otherwise NO_TRADE.

CLI:
  python3 gate_check.py --stretch 0.42 --adx 18 --rsi 29
  python3 gate_check.py --close 49800 --vwap 50000 --adx 18 --rsi 29
  python3 gate_check.py --stretch 0.42 --adx 31 --rsi 29 --json
Exit code: 0 = BUY, 1 = NO_TRADE, 2 = bad input.
"""
import argparse
import json
import sys

DEFAULTS = {"deviation_pct": 0.35, "adx_max": 25.0, "rsi_max": 35.0}


def check_gate(stretch_pct, adx, rsi, deviation_pct=0.35, adx_max=25.0, rsi_max=35.0):
    """Return the gate verdict dict for one bar's readings."""
    for name, value in (("stretch_pct", stretch_pct), ("adx", adx), ("rsi", rsi)):
        if value is None or not isinstance(value, (int, float)):
            raise ValueError(f"{name} must be a number")
    if not 0 <= adx <= 100:
        raise ValueError("adx must be between 0 and 100")
    if not 0 <= rsi <= 100:
        raise ValueError("rsi must be between 0 and 100")
    conditions = [
        {"name": "stretched", "reading": stretch_pct, "rule": f"> {deviation_pct}",
         "pass": stretch_pct > deviation_pct,
         "detail": f"close is {stretch_pct:.2f}% below VWAP (needs > {deviation_pct}%)"},
        {"name": "ranging", "reading": adx, "rule": f"< {adx_max:g}",
         "pass": adx < adx_max,
         "detail": f"ADX {adx:g} (needs < {adx_max:g}: ranging, not trending)"},
        {"name": "oversold", "reading": rsi, "rule": f"< {rsi_max:g}",
         "pass": rsi < rsi_max,
         "detail": f"RSI {rsi:g} (needs < {rsi_max:g}: oversold)"},
    ]
    buy = all(c["pass"] for c in conditions)
    failed = [c["name"] for c in conditions if not c["pass"]]
    return {
        "verdict": "BUY" if buy else "NO_TRADE",
        "conditions": conditions,
        "failed": failed,
        "summary": ("All three hold -> market buy (only when flat), target VWAP, "
                    "stop 1.5xATR below signal close, time stop 120 bars."
                    if buy else
                    "Gate closed (" + ", ".join(failed) + ") -> no trade; the strategy waits."),
        "thresholds": {"deviation_pct": deviation_pct, "adx_max": adx_max, "rsi_max": rsi_max},
    }


def stretch_from_prices(close, vwap):
    if vwap <= 0:
        raise ValueError("vwap must be > 0")
    return (vwap - close) / vwap * 100.0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--stretch", type=float, help="percent the close is below VWAP")
    ap.add_argument("--close", type=float, help="bar close (with --vwap, instead of --stretch)")
    ap.add_argument("--vwap", type=float, help="daily VWAP (with --close)")
    ap.add_argument("--adx", type=float, required=True, help="ADX(14) reading")
    ap.add_argument("--rsi", type=float, required=True, help="RSI(14) reading")
    ap.add_argument("--deviation-pct", type=float, default=DEFAULTS["deviation_pct"])
    ap.add_argument("--adx-max", type=float, default=DEFAULTS["adx_max"])
    ap.add_argument("--rsi-max", type=float, default=DEFAULTS["rsi_max"])
    ap.add_argument("--json", action="store_true", help="print JSON verdict")
    args = ap.parse_args(argv)
    try:
        if args.stretch is not None:
            stretch = args.stretch
        elif args.close is not None and args.vwap is not None:
            stretch = stretch_from_prices(args.close, args.vwap)
        else:
            ap.error("give --stretch, or --close and --vwap")
        result = check_gate(stretch, args.adx, args.rsi,
                            args.deviation_pct, args.adx_max, args.rsi_max)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for c in result["conditions"]:
            print(f"[{'PASS' if c['pass'] else 'FAIL'}] {c['name']:<10} {c['detail']}")
        print(result["verdict"] + ": " + result["summary"])
    return 0 if result["verdict"] == "BUY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
