import requests
import pandas as pd


def get_candles(interval=5, count=720):
    url = "https://api.kraken.com/0/public/OHLC"
    params = {"pair": "XBTUSD", "interval": interval}
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()
    if data.get("error"):
        raise Exception(data["error"])
    key = [k for k in data["result"] if k != "last"][0]
    rows = data["result"][key]
    df = pd.DataFrame(
        rows,
        columns=["time", "open", "high", "low", "close", "vwap", "volume", "count"],
    )
    df["time"] = pd.to_datetime(df["time"], unit="s")
    for c in ["open", "high", "low", "close", "volume"]:
        df[c] = df[c].astype(float)
    df = df[["time", "open", "high", "low", "close", "volume"]]
    return df.tail(count).reset_index(drop=True)


if __name__ == "__main__":
    df = get_candles()
    print(df.tail())
    print("Candles:", len(df))
