"""Volatility-scaled breakout bot for 1h Solana bars (long only).

Every 4 bars it ranks the universe by 12h return divided by realised
volatility, keeps the best three names that also sit above their 24h EMA,
and sizes them inversely to volatility (each capped under the 25% weight
cap). New risk is scaled down in the thin 03:00-06:00 UTC hours, and the
book is flattened in the last bars of each 72-bar window. Deterministic:
no clock, environment or randomness is read; bar time comes from state.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "vendor"))
import makefun_bars

HISTORY = {}
MIN_NOTIONAL = 1_000_000  # quote units (1 USDC at 6dp)


def ema(values, span):
    k = 2.0 / (span + 1)
    out = values[0]
    for v in values[1:]:
        out = v * k + out * (1 - k)
    return out


def realised_vol(closes, span=24):
    rets = [math.log(closes[i] / closes[i - 1])
            for i in range(max(1, len(closes) - span), len(closes))]
    if len(rets) < 6:
        return None
    mean = sum(rets) / len(rets)
    var = sum((r - mean) ** 2 for r in rets) / len(rets)
    return math.sqrt(var)


def targets(state):
    """Desired weight per symbol (fraction of equity), best three only."""
    scored = []
    for symbol in sorted(state.symbols):
        closes = HISTORY.get(symbol, [])
        if len(closes) < 26:
            continue
        vol = realised_vol(closes)
        if not vol or vol <= 0:
            continue
        ret12 = closes[-1] / closes[-13] - 1.0
        breakout = closes[-1] >= max(closes[-25:-1]) * 0.995
        above_trend = closes[-1] > ema(closes[-48:], 24)
        score = ret12 / (vol * math.sqrt(12))
        if score > 0.35 and above_trend and (breakout or ret12 > 0.02):
            scored.append((score, symbol, vol))
    scored.sort(reverse=True)
    picks = scored[:3]
    if not picks:
        return {}
    # thin-hours filter: scale fresh risk down, never fully off
    hour = (state.t // 3_600_000) % 24 if state.t > 0 else 12
    scale = 0.65 if 3 <= hour < 6 else 1.0
    inv = {sym: 1.0 / vol for _, sym, vol in picks}
    total_inv = sum(inv.values())
    out = {}
    for _, sym, _vol in picks:
        weight = 0.72 * scale * inv[sym] / total_inv
        out[sym] = min(weight, 0.235)  # stay under the 25% cap
    return out


def on_batch(state, batch):
    for bar in batch["bars"]:
        HISTORY.setdefault(bar["symbol"], []).append(int(bar["c"]))
    if state.warming_up:
        return []
    seq = state.seq - state.warmup_bars
    orders = []
    # flatten into the close of each 72-bar window
    if seq % 72 >= 69:
        for symbol in sorted(state.positions):
            qty = state.positions[symbol].qty
            if qty > 0:
                orders.append({"side": "sell", "symbol": symbol, "qty": qty,
                               "max_slippage_bps": 300})
        return orders
    if seq % 4 != 0:
        return []
    want = targets(state)
    equity = state.equity
    # sell whatever is no longer wanted, or is far above target
    for symbol in sorted(state.positions):
        held = state.positions[symbol]
        value = state.value(symbol, held.qty)
        goal = int(want.get(symbol, 0.0) * equity)
        closes = HISTORY.get(symbol, [])
        if len(closes) >= 24 and closes[-1] < 0.94 * max(closes[-24:]):
            goal = 0  # 6% trailing stop from the 24h high
        if value > goal + equity // 20 and held.qty > 0:
            frac = 1.0 if goal == 0 else (value - goal) / value
            qty = int(held.qty * frac)
            if qty > 0:
                orders.append({"side": "sell", "symbol": symbol, "qty": qty,
                               "max_slippage_bps": 250})
    # buy up to target with the cash on hand (sells settle next bar)
    cash = state.cash
    for symbol in sorted(want):
        held = state.positions.get(symbol)
        value = state.value(symbol, held.qty) if held else 0
        goal = int(want[symbol] * equity)
        spend = min(goal - value, cash, state.weight_room(symbol))
        if spend > max(MIN_NOTIONAL, equity // 50):
            orders.append({"side": "buy", "symbol": symbol,
                           "notional_quote_units": spend,
                           "max_slippage_bps": 250})
            cash -= spend
    return orders[:16]


if __name__ == "__main__":
    makefun_bars.run(on_batch)
