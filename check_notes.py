import json
import pandas as pd
from fetch_data import get_candles

HORIZON_MIN = 60
SIDEWAYS_PCT = 0.5
BREAK_PCT = 0.1


def grade(note, df):
    t = pd.to_datetime(note["time"])
    end = t + pd.Timedelta(minutes=HORIZON_MIN)
    if df["time"].iloc[-1] < end:
        return None
    future = df[(df["time"] > t) & (df["time"] <= end)]
    if future.empty:
        return None
    start = note["price"]
    last = float(future["close"].iloc[-1])
    change = (last - start) / start * 100
    kind = note["type"]
    claim = note["claim"]

    if kind in ("trend", "structure"):
        if claim in ("up", "higher highs and higher lows"):
            return "right" if change > 0 else "wrong"
        if claim in ("down", "lower highs and lower lows"):
            return "right" if change < 0 else "wrong"
        if claim == "sideways":
            return "right" if abs(change) <= SIDEWAYS_PCT else "wrong"
        return "skip"

    level = float(claim)
    if kind == "resistance":
        broke = float(future["close"].max()) > level * (1 + BREAK_PCT / 100)
        return "wrong" if broke else "right"
    if kind == "support":
        broke = float(future["close"].min()) < level * (1 - BREAK_PCT / 100)
        return "wrong" if broke else "right"
    return "skip"


if __name__ == "__main__":
    with open("notes_history.json") as f:
        history = json.load(f)
    df = get_candles()
    graded = 0
    for note in history:
        if note.get("checked"):
            continue
        result = grade(note, df)
        if result is None:
            continue
        note["checked"] = True
        note["result"] = result
        graded += 1

    done = [n for n in history if n.get("checked") and n.get("result") in ("right", "wrong")]
    print("Graded this run:", graded)
    for kind in ("trend", "structure", "resistance", "support"):
        group = [n for n in done if n["type"] == kind]
        if group:
            right = sum(1 for n in group if n["result"] == "right")
            print(kind, ":", right, "right out of", len(group))

    with open("notes_history.json", "w") as f:
        json.dump(history, f, indent=2)
