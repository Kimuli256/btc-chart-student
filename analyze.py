import json
import pandas as pd
from fetch_data import get_candles


def find_swings(df, n=3):
    highs, lows = [], []
    for i in range(n, len(df) - n):
        window = df.iloc[i - n : i + n + 1]
        if df["high"].iloc[i] == window["high"].max():
            highs.append(i)
        if df["low"].iloc[i] == window["low"].min():
            lows.append(i)
    return highs, lows


def write_notes(df):
    notes = []
    highs, lows = find_swings(df)
    price = df["close"].iloc[-1]
    now = str(df["time"].iloc[-1])

    ema_fast = df["close"].ewm(span=20).mean().iloc[-1]
    ema_slow = df["close"].ewm(span=50).mean().iloc[-1]
    if ema_fast > ema_slow and price > ema_fast:
        trend = "up"
    elif ema_fast < ema_slow and price < ema_fast:
        trend = "down"
    else:
        trend = "sideways"
    notes.append({
        "time": now, "type": "trend", "claim": trend, "price": price,
    })

    if len(highs) >= 2 and len(lows) >= 2:
        h1, h2 = df["high"].iloc[highs[-2]], df["high"].iloc[highs[-1]]
        l1, l2 = df["low"].iloc[lows[-2]], df["low"].iloc[lows[-1]]
        if h2 > h1 and l2 > l1:
            structure = "higher highs and higher lows"
        elif h2 < h1 and l2 < l1:
            structure = "lower highs and lower lows"
        else:
            structure = "mixed"
        notes.append({
            "time": now, "type": "structure", "claim": structure, "price": price,
        })

    recent_highs = [df["high"].iloc[i] for i in highs[-5:]]
    recent_lows = [df["low"].iloc[i] for i in lows[-5:]]
    above = [h for h in recent_highs if h > price]
    below = [l for l in recent_lows if l < price]
    if above:
        notes.append({
            "time": now, "type": "resistance", "claim": min(above), "price": price,
        })
    if below:
        notes.append({
            "time": now, "type": "support", "claim": max(below), "price": price,
        })
    return notes


if __name__ == "__main__":
    df = get_candles()
    notes = write_notes(df)
    for n in notes:
        print(n)
    with open("latest_notes.json", "w") as f:
        json.dump(notes, f, indent=2, default=str)
