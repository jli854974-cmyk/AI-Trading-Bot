from binance.client import Client

client = Client()

import requests
import pandas as pd

BASE_URL = "https://api.binance.com/api/v3/klines"


def get_klines(
    symbol="BTCUSDT",
    interval="15m",
    limit=5000
):

    all_data = []

    end_time = None

    while len(all_data) < limit:

        fetch = min(1000, limit - len(all_data))

        params = {
            "symbol": symbol,
            "interval": interval,
            "limit": fetch
        }

        if end_time:
            params["endTime"] = end_time

        r = requests.get(BASE_URL, params=params, timeout=10)
        r.raise_for_status()
        data = r.json()

        if isinstance(data, dict):
            raise Exception(f"Binance API Error: {data}")

        if not data:
            break

        all_data = data + all_data

        end_time = data[0][0] - 1

    df = pd.DataFrame(
        all_data,
        columns=[
            "time",
            "open",
            "high",
            "low",
            "close",
            "volume",
            "close_time",
            "quote_volume",
            "trades",
            "buy_base",
            "buy_quote",
            "ignore"
        ]
    )

    # 刪除重複K棒
    df = df.drop_duplicates(subset="time")


    # 時間轉換
    df["time"] = pd.to_datetime(df["time"], unit="ms")

    # 設定時間索引
    df.set_index("time", inplace=True)

    # 依時間排序
    df.sort_index(inplace=True)

    # 數值轉 float
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = df[col].astype(float)

    df = df[[
        "open",
        "high",
        "low",
        "close",
        "volume"
    ]]
    
    return df