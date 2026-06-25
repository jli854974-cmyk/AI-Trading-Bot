from market import get_klines
from indicators import prepare_dataframe
from strategy import signal

klines = get_klines()

df = prepare_dataframe(klines)

print(df[["close", "EMA20", "EMA50", "RSI", "MACD", "Signal"]].tail())

print("\nAI 建議：", signal(df))

from dashboard import run_dashboard
run_dashboard(df, signal(df))
