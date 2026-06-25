from market import get_klines
from indicators import prepare_dataframe
from strategy import signal

klines = get_klines()

df = prepare_dataframe(klines)

print(df[["close", "EMA20", "EMA50", "RSI", "MACD", "Signal"]].tail())

ai = signal(df)

print("\nAI 建議：", ai["action"])
print("信心：", ai["confidence"], "%")

print("\n分析：")
for reason in ai["reasons"]:
    print("-", reason)