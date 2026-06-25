import mplfinance as mpf

def show_chart(df):
    apds = [
        mpf.make_addplot(df["EMA20"]),
        mpf.make_addplot(df["EMA50"]),
    ]

    mpf.plot(
        df,
        type="candle",
        style="yahoo",
        volume=True,
        addplot=apds,
        title="BTCUSDT 15m",
    )