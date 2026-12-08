#!/usr/bin/env python3
"""Luis's entry: Prediction - Solana's Lowest Price in the Next 24 Hours.

Writes exactly one line to /output/entry.txt (or $SOLANA_OUTPUT_DIR/entry.txt
for local testing): a single predicted lowest SOL price in USD for the next
24 hours, plus a short reason.

Method: support-shelf retest (no network, no randomness, no clock).
  The program ships a small market snapshot taken from live public sources
  at build time (8 Dec 2026 ~14:14 UTC: Binance via Finnhub, CoinGecko /
  CoinGlass) and derives the call from it deterministically:

  - Reference price: ~$59.90 (SOL/USDT, Binance)
  - Daily lows: Dec 5 $53.02, Dec 6 $56.49, Dec 7 $58.94, Dec 8 $58.68
  - 7-day change: about -17%, 30-day change: about -31%
  - The downtrend is intact: SOL broke below the $60 psychological level
    and today's intraday low ($58.68) already undercuts Dec 7's low.

  The call: the next shelf down is the lowest daily low of the last two
  completed sessions (Dec 6: $56.49, Dec 7: $58.94) -> $56.49. The slide
  breaks today's $58.68 floor and retests the Dec 6 low before finding
  buyers. One exact number, no range, no hedge.

Deterministic: same input constants, same output line, every run.
Python 3 stdlib only.
"""

import os

# Market snapshot at build time, 8 Dec 2026 ~14:14 UTC.
# Sources: Binance SOL/USDT via Finnhub; CoinGecko / CoinGlass daily candles.
REFERENCE_PRICE_USD = 59.90
DAILY_LOWS_USD = {  # completed sessions + today intraday, USD
    "2026-12-05": 53.02,
    "2026-12-06": 56.49,
    "2026-12-07": 58.94,
    "2026-12-08": 58.68,  # intraday low so far
}
CHANGE_7D_PCT = -17.4
CHANGE_30D_PCT = -31.0
PSYCHOLOGICAL_LEVEL_USD = 60.00


def predict_low() -> float:
    """Lowest low of the last two completed sessions (Dec 6-7).

    Dec 5's $53.02 was a capitulation wick, not a shelf: the market spent
    the next two sessions building higher lows ($56.49, then $58.94) before
    rolling over again. The retest target is the lower shelf of that
    two-session base.
    """
    completed = ["2026-12-06", "2026-12-07"]
    return min(DAILY_LOWS_USD[d] for d in completed)


def main() -> None:
    low = predict_low()
    today_low = DAILY_LOWS_USD["2026-12-08"]
    assert low < today_low < REFERENCE_PRICE_USD < PSYCHOLOGICAL_LEVEL_USD
    line = (
        f"Lowest SOL ${low:.2f} in the next 24h - retests the Dec 6 low "
        f"as the {CHANGE_7D_PCT:.0f}% weekly slide breaks today's "
        f"${today_low:.2f} floor."
    )
    assert 1 <= len(line) <= 180, f"line is {len(line)} chars"
    out_dir = os.environ.get("SOLANA_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
        fh.write(line + "\n")


if __name__ == "__main__":
    main()
