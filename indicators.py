import pandas as pd
import ta

def prepare_dataframe(klines):
    df = pd.DataFrame(klines)

    df = df.iloc[:, :6]

    df.columns = [
        "time",
        "open",
        "high",
        "low",
        "close",
        "volume"
    ]

    numeric_columns = ["open", "high", "low", "close", "volume"]

    df[numeric_columns] = df[numeric_columns].apply(pd.to_numeric)

    df["EMA20"] = ta.trend.ema_indicator(df["close"], window=20)
    df["EMA50"] = ta.trend.ema_indicator(df["close"], window=50)

    df["RSI"] = ta.momentum.rsi(df["close"], window=14)

    macd = ta.trend.MACD(df["close"])

    df["MACD"] = macd.macd()
    df["Signal"] = macd.macd_signal()

    df["time"] = pd.to_datetime(df["time"], unit="ms")

    df.set_index("time", inplace=True)
     
    return df