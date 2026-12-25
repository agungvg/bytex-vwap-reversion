# Pitch — VWAP Mean Reversion (range regime only)

## One-liner

A long-only BYTEX strategy that buys dips stretched below VWAP only when ADX says the
market is ranging — with a VWAP target, an ATR stop, and a time stop, all as one
checkable strategy document.

## 30-second version

Most mean-reversion strategies die in trends: they keep buying a dip that is actually
a downtrend. This one gates the entry on regime. Three conditions must hold on the
same 1-minute bar — close stretched more than 0.35% below the daily VWAP, ADX(14)
below 25 so the market is ranging, RSI(14) below 35 so the stretch is exhaustion.
Then it buys once, risks 0.5% of balance against a 1.5×ATR stop, takes profit at the
VWAP line, and closes on a 120-bar time stop if the snap-back never comes.

It is written as a BYTEX version-2 strategy document — a typed node graph, not
compiled code — so a reviewer can read every rule, validate it with the CLI
(valid, 0 warnings), re-run the pinned backtest config on the seeded 10,000-bar
catalog, and get the same numbers we report. The same document runs unchanged in a
live node. A small CLI/MCP gate-check tool exposes the same entry logic outside the
engine, with tests.

## Why it fits BYTEX

- **Documents, not just code.** Shows the strategy-document path end to end:
  indicators → conditions → order action → risk exit, with named parameters a
  reviewer can sweep.
- **Reproducible by construction.** Pinned market, balances, parameters and seeded
  data; figures quoted from the engine's own `result.json`, never a spreadsheet.
- **Risk first.** Risk-percent sizing, volatility-scaled stop, time stop, one
  position at a time. The exits are the strategy.

## What we are not claiming

No alpha claim, no live-trading claim, no cherry-picked window. The submitted run
**loses**: 100,000 → 99,195.66 USDT (−804.34, −0.80%), 42 orders, 39 fills, 14 closed
positions, 35.7% win rate, 696.80 USDT commissions, max drawdown 998.28 USDT,
profit factor 0.25. That is the expected outcome on a seeded random walk with no mean
to revert to and ~0.20% round-trip fees against a 0.35% target. The numbers ship
as-is; the entry is the gated design and the reproducible report.

## Links

- Repo: https://github.com/agungvg/bytex-vwap-reversion
- Demo page: https://bytex-vwap-reversion.vercel.app
- Demo video: https://github.com/agungvg/bytex-vwap-reversion/blob/main/docs/demo.mp4

## Tracks

Strategy · Run report — by agungvg.
