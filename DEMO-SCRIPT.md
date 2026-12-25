# Demo script — ~2 minutes (as recorded in `docs/demo.mp4`)

English TTS narration, burned-in captions (sidecars: `docs/demo.srt`, `docs/demo.vtt`),
real screens: the live demo page, the equity chart plotted from `result.json`, and the
gate-check CLI output. Figures read aloud are the final run numbers.

## 0:00 — Hook (demo page, top)

> "Mean reversion dies in trends. This BYTEX strategy buys dips below VWAP only
> when the market is actually ranging."

## Gate (demo page, entry rules + simulator)

> "Three conditions, same one-minute bar: stretched more than zero point three five
> percent below VWAP, ADX under twenty-five, RSI under thirty-five. Watch the gate
> close when ADX rises: trend means no trade."

## Exits (demo page, exit table)

> "Target is the VWAP line. Stop is one-and-a-half ATR. And a one-hundred-twenty-bar
> time stop closes a reversion that never comes. The exits are the strategy."

## Proof it runs (equity chart + figures from `result.json`)

> "Validated with zero warnings on engine commit 0cc833da, then backtested on the
> seeded ten-thousand-bar catalog. Honest result: it loses. One hundred thousand
> becomes ninety-nine thousand one hundred ninety-five point six six USDT — down
> zero point eight percent, fourteen closed trades, thirty-five point seven percent
> win rate. A random walk has no mean to revert to, so commissions eat the trade.
> That is the expected outcome, reported as-is."

## Gate tool (terminal)

```sh
python3 tools/gate_check.py --stretch 0.42 --adx 18 --rsi 29   # BUY
python3 tools/gate_check.py --stretch 0.42 --adx 31 --rsi 29   # NO_TRADE
```

> "The same gate ships as a small CLI and MCP tool, with twelve tests, so anyone can
> check a reading without running the engine."

## Close (honest limits)

> "No alpha claim. The contribution is the regime gate, the risk exits, and a report
> anyone can reproduce. Code, result file and this video are in the repository."

End card: VWAP Mean Reversion (range regime only) · agungvg · https://bytex-vwap-reversion.vercel.app
