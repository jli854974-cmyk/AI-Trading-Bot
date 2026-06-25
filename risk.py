def calculate_position_size(balance, risk_percent, entry_price, stop_loss_price):
    """
    根據帳戶資金與停損距離，計算建議倉位大小
    """

    risk_amount = balance * (risk_percent / 100)

    stop_distance = abs(entry_price - stop_loss_price)

    if stop_distance == 0:
        return 0

    position_size = risk_amount / stop_distance

    return round(position_size, 4)

def risk_management(df, action):

    last = df.iloc[-1]

    price = last["close"]
    atr = last["ATR"]

    if action == "🟢 做多":

        stop = price - atr * 1.5
        tp1 = price + atr * 2
        tp2 = price + atr * 4

    elif action == "🔴 做空":

        stop = price + atr * 1.5
        tp1 = price - atr * 2
        tp2 = price - atr * 4

    else:

        stop = None
        tp1 = None
        tp2 = None

    return stop, tp1, tp2