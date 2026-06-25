from market import get_klines
from indicators import prepare_dataframe
from strategy import signal
from support import find_support_resistance


def analyze_timeframe(interval):

    klines = get_klines(interval=interval)

    df = prepare_dataframe(klines)

    support, resistance = find_support_resistance(df)

    ai = signal(df, support, resistance)

    return ai


def overall_signal():

    m15 = analyze_timeframe("15m")
    h1 = analyze_timeframe("1h")
    h4 = analyze_timeframe("4h")

    actions = [
        m15["action"],
        h1["action"],
        h4["action"]
    ]

    long_count = actions.count("🟢 做多")
    short_count = actions.count("🔴 做空")

    if long_count >= 2:
        final = "🟢 強烈做多"

    elif short_count >= 2:
        final = "🔴 強烈做空"

    else:
        final = "🟡 觀望"

    return final, m15, h1, h4