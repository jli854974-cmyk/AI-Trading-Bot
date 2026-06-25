def signal(df):

    last = df.iloc[-1]

    if (
        last["EMA20"] > last["EMA50"]
        and last["MACD"] > last["Signal"]
        and last["RSI"] > 55
    ):
        return "🟢 做多"

    elif (
        last["EMA20"] < last["EMA50"]
        and last["MACD"] < last["Signal"]
        and last["RSI"] < 45
    ):
        return "🔴 做空"

    else:
        return "🟡 觀望"