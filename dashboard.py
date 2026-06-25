from chart import build_chart
from multi_timeframe import overall_signal
from risk import risk_management
from support import find_support_resistance
from dash import Dash, dcc, html, Input, Output
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from market import get_klines
from indicators import prepare_dataframe
from strategy import signal

app = Dash(__name__, external_stylesheets=[dbc.themes.DARKLY])

app.layout = dbc.Container([

    html.H2("🤖 AI Crypto Trading Bot"),

    dcc.Dropdown(
        id="timeframe",
        options=[
        {"label": "15 分鐘", "value": "15m"},
        {"label": "1 小時", "value": "1h"},
        {"label": "4 小時", "value": "4h"},
        ],
        value="15m",
        clearable=False,
        style={
            "color": "black",
            "width": "250px",
            "marginBottom": "20px"
        } 
    ),
    html.Div(id="ai-status"),

    dcc.Graph(id="chart"),

    dcc.Interval(
        id="update",
        interval=5000,
        n_intervals=0
    )

], fluid=True)


@app.callback(
    Output("chart", "figure"),
    Output("ai-status", "children"),
    Input("update", "n_intervals"),
    Input("timeframe", "value")
)
def update_dashboard(n, timeframe):

    klines = get_klines(interval=timeframe)

    df = prepare_dataframe(klines)

    support, resistance = find_support_resistance(df)
    
    fig = build_chart(df)

    fig.add_trace(
        go.Bar(
            x=df.index,
            y=df["volume"],
            name="Volume"
        ),
        row=2,
        col=1
    )

    fig.add_trace(
        go.Scatter(
            x=df.index,
            y=df["MACD"],
            name="MACD"
        ),
        row=3,
        col=1
    )

    fig.add_trace(
        go.Scatter(
            x=df.index,
            y=df["Signal"],
            name="Signal"
        ),
        row=3,
        col=1
    )

    fig.add_trace(
        go.Scatter(
            x=df.index,
            y=df["RSI"],
            name="RSI"
        ),
        row=4,
        col=1
    )

    fig.add_hline(
        y=70,
        row=4,
        col=1,
        line_dash="dash"
    )

    fig.add_hline(
        y=30,
        row=4,
        col=1,
        line_dash="dash"
    )

    fig.add_trace(
        go.Scatter(
            x=df.index,
            y=df["ADX"],
            name="ADX"
        ),
        row=5,
        col=1
    )

    fig.add_hline(
        y=25,
        row=5,
        col=1,
        line_dash="dash"
    )

    last = df.iloc[-1]

    trend = "🟡 盤整"
    trend_color = "orange"

    if last["EMA20"] > last["EMA50"]:
        trend = "🟢 多頭趨勢"
        trend_color = "lime"

    elif last["EMA20"] < last["EMA50"]:
        trend = "🔴 空頭趨勢"
        trend_color = "red"

    # ===== 歷史 BUY / SELL 訊號 =====

    buy_points = (
        (df["EMA20"] > df["EMA50"]) &
        (df["EMA20"].shift(1) <= df["EMA50"].shift(1)) &
        (df["ADX"] > 25)
    )

    buy_points = buy_points & (~buy_points.shift(1).fillna(False))

    sell_points = (
        (df["EMA20"] < df["EMA50"]) &
        (df["EMA20"].shift(1) >= df["EMA50"].shift(1)) &
        (df["ADX"] > 25)
    )

    sell_points = sell_points & (~sell_points.shift(1).fillna(False))

    fig.add_trace(
        go.Scatter(
            x=df.index[buy_points],
            y=df["low"][buy_points] * 0.998,
            mode="markers",
            marker=dict(
                symbol="triangle-up",
                size=16,
                color="lime"
            ),
            name="BUY"
        ),
        row=1,
        col=1
    )

    fig.add_trace(
        go.Scatter(
            x=df.index[sell_points],
            y=df["high"][sell_points] * 1.002,
            mode="markers",
            marker=dict(
                symbol="triangle-down",
                size=16,
                color="red"
            ),
            name="SELL"
        ),
        row=1,
        col=1
    )

    fig.add_hline(
        y=support,
        row=1,
        col=1,
        line_color="lime",
        line_width=2,
        line_dash="dash",
        annotation_text="Support"
    )

    fig.add_hline(
        y=resistance,
        row=1,
        col=1,
        line_color="red",
        line_width=2,
        line_dash="dash",
        annotation_text="Resistance"
    )

    ai = signal(df, support, resistance)
    print("========== AI ==========")
    print(ai)
    print("========================")

    final_ai, m15, h1, h4 = overall_signal()

    stop, tp1, tp2 = risk_management(
    df,
    ai["action"]
    )

    if stop is not None:

       entry = last["close"]

       fig.add_annotation(
           x=df.index[-1],
           y=entry,
           xref="x",
           yref="y",
           text=f"⚪ Entry {entry:.2f}",
           row=1,
           col=1,
           showarrow=False,
           bgcolor="white",
           font=dict(color="black"),
           xshift=70,
           yshift=60
    )

       fig.add_annotation(
           x=df.index[-1],
           y=stop,
           xref="x",
           yref="y",
           text=f"🔴 Stop {stop:.2f}",
           row=1,
           col=1,
           showarrow=False,
           bgcolor="red",
           font=dict(color="white"),
           xshift=70,
           yshift=-60
       )
       fig.add_annotation(
           x=df.index[-1],
           y=tp1,
           xref="x",
           yref="y",
           text=f"🟡 TP1 {tp1:.2f}",
           row=1,
           col=1,
           showarrow=False,
           bgcolor="orange",
           font=dict(color="white"),
           xshift=70,
           yshift=20
       )

       fig.add_annotation(
           x=df.index[-1],
           y=tp2,
           xref="x",
           yref="y",
           text=f"🟢 TP2 {tp2:.2f}",
           row=1,
           col=1,
           showarrow=False,
           bgcolor="green",
           font=dict(color="white"),
           xshift=70,
           yshift=-20
       )

    fig.update_layout(

        template="plotly_dark",

        xaxis_rangeslider_visible=False,

        height=1100,

        showlegend=True,

        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
    )

    fig.update_yaxes(
        fixedrange=False
    )

    fig.update_xaxes(
        rangeslider_visible=False
    )

    stars = "⭐" * min(5, ai["confidence"] // 20)

    status = html.Div([

    html.H3(f"AI 建議：{ai['action']}"),

    html.H4(f"AI Score：{ai['confidence']} /100"),

    html.H4(
        f"目前趨勢：{trend}",
        style={"color": trend_color}
    ),

    html.H4(stars),

    html.Hr(),

    html.H4("AI 評分細節"),

    html.P(f"EMA：{ai['score_detail']['EMA']} 分"),

    html.P(f"MACD：{ai['score_detail']['MACD']} 分"),

    html.P(f"RSI：{ai['score_detail']['RSI']} 分"),

    html.P(f"成交量：{ai['score_detail']['Volume']} 分"),

    html.P(f"ADX：{ai['score_detail']['ADX']} 分"),

    html.P(f"支撐：{ai['score_detail']['Support']} 分"),

    html.P(f"布林：{ai['score_detail']['Bollinger']} 分"),

    html.Hr(),

    html.H5(f"進場價：{last['close']:.2f}"),

    html.H5(
        f"止損：{stop:.2f}" if stop is not None else "止損：--"
    ),

    html.H5(
        f"TP1：{tp1:.2f}" if tp1 is not None else "TP1：--"
    ),

    html.H5(
        f"TP2：{tp2:.2f}" if tp2 is not None else "TP2：--"
    ),

    html.Hr(),

    html.H4("多時間框架"),

    html.P(f"15m：{m15['action']} ({m15['confidence']}%)"),

    html.P(f"1h：{h1['action']} ({h1['confidence']}%)"),

    html.P(f"4h：{h4['action']} ({h4['confidence']}%)"),

    html.H4(f"綜合判斷：{final_ai}"),

    html.Hr(),

    html.H5("分析："),

    html.Ul([
        html.Li(x)
        for x in ai["reasons"]
    ])

])

    return fig, status


if __name__ == "__main__":
    app.run(debug=False)