"""Generate a simple trading signal from historical closing prices."""

import json
import math
import sys


def recommend(request):
    if not isinstance(request, dict):
        raise ValueError("request must be a JSON object")

    symbol = request.get("symbol")
    if not isinstance(symbol, str) or not symbol.strip():
        raise ValueError("symbol must be a non-empty string")

    short_window = request.get("short_window", 5)
    long_window = request.get("long_window", 20)
    if (type(short_window) is not int or type(long_window) is not int
            or short_window < 1 or long_window <= short_window):
        raise ValueError("windows must be integers with 1 <= short_window < long_window")

    prices = request.get("prices")
    if not isinstance(prices, list) or len(prices) < long_window:
        raise ValueError("prices must contain at least long_window closing prices")

    values = []
    for price in prices:
        if type(price) not in (int, float):
            raise ValueError("prices must be finite positive numbers")
        try:
            value = float(price)
        except OverflowError:
            raise ValueError("prices must be finite positive numbers") from None
        if not math.isfinite(value) or value <= 0:
            raise ValueError("prices must be finite positive numbers")
        values.append(value)

    recent = values[-long_window:]
    scale = max(recent)
    normalized = [value / scale for value in recent]
    short_average = math.fsum(normalized[-short_window:]) / short_window
    long_average = math.fsum(normalized) / long_window
    if math.isclose(short_average, long_average, rel_tol=1e-9, abs_tol=0.0):
        signal = "HOLD"
    elif short_average > long_average:
        signal = "BUY"
    else:
        signal = "SELL"

    return {
        "symbol": symbol,
        "recommendation": signal,
        "short_window": short_window,
        "long_window": long_window,
    }


def main():
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        request = json.load(sys.stdin)
        response = recommend(request)
    except (ValueError, RecursionError) as error:
        print(f"Invalid request: {error}", file=sys.stderr)
        return 1
    json.dump(response, sys.stdout, allow_nan=False)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
