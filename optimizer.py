from backtesting import Backtest

from backtest import EMAStrategy

from market import get_klines
from indicators import prepare_dataframe

df = prepare_dataframe(get_klines(limit=1000))

df = df.rename(columns={
    "open": "Open",
    "high": "High",
    "low": "Low",
    "close": "Close",
    "volume": "Volume"
})
best_return = -999
best_setting = None

for sl in [1, 1.2, 1.5, 2]:

    for tp in [2, 3, 4, 5]:

        EMAStrategy.sl_atr = sl
        EMAStrategy.tp_atr = tp

        bt = Backtest(
            df,
            EMAStrategy,
            cash=100000,
            commission=0.001,
            finalize_trades=True
        )

        result = bt.run()

        ret = result["Return [%]"]

        if ret > best_return:

            best_return = ret
            best_setting = (sl, tp, result)

sl, tp, result = best_setting

print("\n========== 最佳策略 ==========")
print(f"SL ATR：{sl}")
print(f"TP ATR：{tp}")
print(f"總報酬：{result['Return [%]']:.2f}%")
print(f"勝率：{result['Win Rate [%]']:.2f}%")
print(f"Profit Factor：{result['Profit Factor']:.2f}")
print(f"Sharpe：{result['Sharpe Ratio']:.2f}")
print(f"Max DD：{result['Max. Drawdown [%]']:.2f}%")