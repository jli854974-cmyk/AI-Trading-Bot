import math
import pandas as pd

from backtesting import Backtest, Strategy
from backtesting.lib import crossover

from market import get_klines
from indicators import prepare_dataframe


# 取得歷史資料
df = prepare_dataframe(
    get_klines(
        symbol="BTCUSDT",
        interval="15m",
        limit=10000
    )
)
print("K棒數量：", len(df))
print(df.head())
print(df.tail())
print(df.index[:5])
print(df.index[-5:])

# backtesting 套件需要欄位名稱首字母大寫
df = df.rename(columns={
    "open": "Open",
    "high": "High",
    "low": "Low",
    "close": "Close",
    "volume": "Volume"
})

class EMAStrategy(Strategy):

    # 可最佳化參數
    rsi_buy = 52
    adx_min = 20
    sl_atr = 1.5
    tp_atr = 3.0

    def init(self):
        self.last_trade_bar = -100
        self.cooldown = 5

        self.stop_price = None

    def next(self):
        
        # ===== 冷卻時間 =====
        if len(self.data) - self.last_trade_bar < self.cooldown:
            return
        
        ema20 = self.data.EMA20[-1]
        ema50 = self.data.EMA50[-1]
        ema200 = self.data.EMA200[-1]

        macd = self.data.MACD[-1]
        signal = self.data.Signal[-1]

        rsi = self.data.RSI[-1]
        volume = self.data.Volume[-1]
        vol_ma = self.data.Volume_MA20[-1]
        volume_ok = volume > vol_ma

        bull = (
            ema20 > ema50
            and ema50 > ema200
        )
        bear = (
            ema20 < ema50
            and ema50 < ema200
        )

        price = self.data.Close[-1]
        adx = self.data.ADX[-1]
        adx_prev = self.data.ADX[-2]

        trend_ok = adx > adx_prev
        atr = self.data.ATR[-1]

        if atr is None or math.isnan(atr) or atr <= 0:
            return
        
        if self.position.is_long:

            new_stop = ema20 - atr * 0.5

            if new_stop > self.stop_price:
                self.stop_price = new_stop

            if price <= self.stop_price:
                self.position.close()
                return
        
        if self.position.is_short:

            new_stop = ema20 + atr * 0.5

            if new_stop < self.stop_price:
                self.stop_price = new_stop

            if price >= self.stop_price:
                self.position.close()
                return

        volatility_ok = atr / price > 0.003
    
        pullback = (
            ema20 - atr
            <= price
            <= ema20 + atr
        )

        macd_long = crossover(
            self.data.MACD,
            self.data.Signal
        )

        macd_short = crossover(
            self.data.Signal,
            self.data.MACD
        )

        long_signal = (
            bull
            and pullback
            and macd_long
            and rsi > self.rsi_buy
        )

        short_signal = (
            bear
            and pullback
            and macd_short
            and rsi < (100 - self.rsi_buy)
        )

        if long_signal:

            if not self.position:

                self.buy(
                    sl=price - atr*self.sl_atr,
                    tp=price + atr*self.tp_atr
                )

                self.stop_price = price - atr * self.sl_atr

        elif short_signal:

            if not self.position:

                self.sell(
                    sl=price + atr*self.sl_atr,
                    tp=price - atr*self.tp_atr
                )

                self.stop_price = price + atr * self.sl_atr

bt = Backtest(
    df,
    EMAStrategy,
    cash=100000,
    commission=0.001,
    exclusive_orders=True
)

result = bt.optimize(

    rsi_buy=range(48,58,2),

    sl_atr=[1.0,1.5,2.0],

    tp_atr=[2.0,2.5,3.0],

    maximize="Profit Factor",

    constraint=lambda p: p.tp_atr > p.sl_atr
)

# ===== 匯出交易紀錄 =====

trades = result["_trades"]

trades.to_csv(
    "trade_history.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n交易紀錄已輸出：trade_history.csv")

print(result)

print("\n===== 最佳參數 =====")
print(f"RSI Buy : {result._strategy.rsi_buy}")
print(f"ADX Min : {result._strategy.adx_min}")
print(f"SL ATR  : {result._strategy.sl_atr}")
print(f"TP ATR  : {result._strategy.tp_atr}")

print("\n========== 回測摘要 ==========")
print(f"總報酬：{result['Return [%]']:.2f}%")
print(f"勝率：{result['Win Rate [%]']:.2f}%")
print(f"交易次數：{result['# Trades']}")
print(f"Profit Factor：{result['Profit Factor']:.2f}")
print(f"Sharpe Ratio：{result['Sharpe Ratio']:.2f}")
print(f"最大回撤：{result['Max. Drawdown [%]']:.2f}%")

bt.plot()