from dash import Dash, dcc, html
import plotly.graph_objects as go

def run_dashboard(df, signal_text):

    fig = go.Figure()

    fig.add_trace(
        go.Candlestick(
            x=df.index,
            open=df["open"],
            high=df["high"],
            low=df["low"],
            close=df["close"],
            name="BTC"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=df.index,
            y=df["EMA20"],
            mode="lines",
            name="EMA20"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=df.index,
            y=df["EMA50"],
            mode="lines",
            name="EMA50"
        )
    )

    app = Dash(__name__)

    app.layout = html.Div([
        html.H1("🤖 AI Crypto Trading Bot"),

        html.H2(f"AI 建議：{signal_text}"),

        dcc.Graph(figure=fig)
    ])

    app.run(debug=False)