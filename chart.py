import plotly.graph_objects as go
from plotly.subplots import make_subplots


def build_chart(df):

    fig = make_subplots(
        rows=5,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.02,
        row_heights=[0.50, 0.12, 0.15, 0.13, 0.10],
        subplot_titles=(
            "BTCUSDT",
            "Volume",
            "MACD",
            "RSI",
            "ADX"
        )
    )

    # K線
    fig.add_trace(
        go.Candlestick(
            x=df.index,
            open=df["open"],
            high=df["high"],
            low=df["low"],
            close=df["close"],
            name="BTC"
        ),
        row=1,
        col=1
    )

    # EMA20
    fig.add_trace(
        go.Scatter(
            x=df.index,
            y=df["EMA20"],
            name="EMA20"
        ),
        row=1,
        col=1
    )

    # EMA50
    fig.add_trace(
        go.Scatter(
            x=df.index,
            y=df["EMA50"],
            name="EMA50"
        ),
        row=1,
        col=1
    )

    # EMA200
    fig.add_trace(
        go.Scatter(
            x=df.index,
            y=df["EMA200"],
            name="EMA200",
            line=dict(color="gold", width=2)
        ),
        row=1,
        col=1
    )

    return fig