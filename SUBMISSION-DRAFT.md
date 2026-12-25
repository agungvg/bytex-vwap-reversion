# DoraHacks submission draft — BYTEX hackathon

> Final figures filled from the real engine run. Paste-ready; links below are live.

## Project name

VWAP Mean Reversion (range regime only) — a gated BYTEX strategy document

## Tagline / short description

Long-only dip-buying below VWAP, gated by ADX regime and RSI exhaustion, with a
VWAP target, ATR stop and time stop — one reproducible BYTEX strategy document.

## Tracks / categories

- [x] Strategy
- [x] Run report

## Description (long)

Most mean-reversion strategies die in trends: they keep buying a dip that is actually
a downtrend. This entry gates the trade on regime.

**Entry — all three on the same 1-minute bar:**

1. Close stretched more than 0.35% below the daily VWAP (`deviationPct`).
2. ADX(14) below 25 (`adxMax`) — the market is ranging, not trending.
3. RSI(14) below 35 (`rsiMax`) — the stretch is exhaustion, not a slow bleed.

Market buy, only when flat, one position at a time. Size is risk-based:
0.5% of balance (`riskPct`) against the stop distance, capped at 25% of balance.
The 0.35% stretch is deliberate: at 0.10% maker / 0.10% taker, a round trip costs
~0.20%, so a smaller stretch cannot pay its own fees.

**Exits:** target at the VWAP at entry; stop 1.5×ATR(14) below the signal close
(`atrMult`); time stop after 120 bars (`timeStopBars`) so a reversion that never
comes is closed instead of hoped for.

The strategy is a BYTEX version-2 strategy document (`agungvg-vwap-reversion`):
a typed node graph — `ind.vwap`, `ind.adx`, `ind.rsi`, `ind.atr`, `ind.distance`,
conditions, order action, risk exit — with named parameters. Validation: **valid,
0 warnings** (engine commit `0cc833da`). The same document backtests from the pinned
config and runs unchanged in a live node. A dependency-free CLI/MCP gate-check tool
(`tools/`) exposes the entry logic with 12 tests.

**Backtest (honest: it loses on this data):** `SIM/BTCUSDT`, 1-minute bars, seeded
synthetic catalog (seed 7, 10,000 bars, 2025-01-01T00:01Z → 2025-01-07T22:40Z),
100,000 USDT starting balance, default parameters, 0.10%/0.10% fees.
Final account value **99,195.66 USDT**, realized P&L **−804.34 USDT (−0.80%)**,
42 orders, 39 fills, 14 closed positions, win rate 35.7%, commissions 696.80 USDT,
max drawdown 998.28 USDT (1.00%), profit factor 0.25. A random walk has no mean to
revert to, so the strategy losing mostly to fees is the expected, checkable outcome —
the run proves the document executes as described, not an edge. All figures from the
engine's `result.json`; re-running the submitted config reproduces them exactly.

**Honest limits:** mean reversion in a range is a known idea; the contribution is the
regime gate and the risk exits as a checkable document, not a claim of alpha.
Simulated results do not predict live trading. Not investment advice.

## Links

| Field | Value |
| --- | --- |
| GitHub profile | https://github.com/agungvg |
| Repository | https://github.com/agungvg/bytex-vwap-reversion |
| Strategy document | https://github.com/agungvg/bytex-vwap-reversion/blob/main/strategy/strategy.json |
| Run report (`result.json`) | https://github.com/agungvg/bytex-vwap-reversion/blob/main/strategy/result.json |
| Demo / explainer page | https://bytex-vwap-reversion.vercel.app |
| Demo video | https://github.com/agungvg/bytex-vwap-reversion/blob/main/docs/demo.mp4 |
| Logo | `assets/logo.png` (512×512) in the repository |

## Team

- agungvg — strategy document, run report, demo page, gate-check tool, video.

## Tech stack

BYTEX engine (commit `0cc833da`, .NET 10), strategy documents v2, `bytex` CLI.
Demo page: one static HTML file, no build step. Gate tool: Python 3 stdlib (CLI + MCP).

## Pre-submit checklist

- [x] All figures real, from `result.json`; no placeholder chart or number anywhere
- [x] Figures match `result.json` (fills, final value, drawdown, fees)
- [x] Data window, source, seed, fees stated; dataset regenerable for reproduction
- [x] Demo page live; video in repo with captions
- [x] Tracks ticked match what shipped (strategy + run report)
