def trend_filter(last):

    if (
        last["EMA20"] > last["EMA50"]
        and last["EMA50"] > last["EMA200"]
    ):
        return "Bull"

    elif (
        last["EMA20"] < last["EMA50"]
        and last["EMA50"] < last["EMA200"]
    ):
        return "Bear"

    return "Sideway"
def momentum_filter(last):

    score = 0
    reasons = []

    if last["MACD"] > last["Signal"]:
        score += 25
        reasons.append("✔ MACD 多頭")

    if last["RSI"] > 55:
        score += 20
        reasons.append("✔ RSI 強勢")

    if last["ADX"] > 20:
        score += 15
        reasons.append("✔ ADX 趨勢形成")

    if last["Volume_Strong"]:
        score += 15
        reasons.append("✔ 成交量放大")

    if last["BB_Low"] <= last["close"] <= last["BB_High"]:
        score += 10
        reasons.append("✔ 布林正常")

    return score, reasons
def risk_filter(last, support, resistance):

    score = 0
    reasons = []

    price = last["close"]

    if price <= support * 1.01:
        score += 10
        reasons.append("✔ 接近支撐")

    if price >= resistance * 0.99:
        reasons.append("✘ 接近壓力")

    return score, reasons

def make_decision(df, support, resistance):

    last = df.iloc[-1]

    trend = trend_filter(last)

    score = 0

    reasons = {}

    # ======================
    # EMA
    # ======================

    ema_score = 0

    if last["EMA20"] > last["EMA50"]:
        ema_score += 10

    if last["EMA50"] > last["EMA200"]:
        ema_score += 10

    if last["close"] > last["EMA20"]:
        ema_score += 5

    score += ema_score

    # ======================
    # MACD
    # ======================

    macd_score = 0

    if last["MACD"] > last["Signal"]:
        macd_score = 20

    score += macd_score

    # ======================
    # RSI
    # ======================

    rsi_score = 0

    if 55 <= last["RSI"] <= 70:
        rsi_score = 15

    elif 45 <= last["RSI"] < 55:
        rsi_score = 8

    else:
        rsi_score = 0

    score += rsi_score

    # ======================
    # Volume
    # ======================

    volume_score = 0

    avg_volume = df["volume"].tail(20).mean()

    if last["volume"] > avg_volume * 1.5:
        volume_score = 10

    elif last["volume"] > avg_volume:
        volume_score = 5

    score += volume_score

    # ======================
    # ADX
    # ======================

    adx_score = 0

    if last["ADX"] > 35:
        adx_score = 15

    elif last["ADX"] > 25:
        adx_score = 10

    elif last["ADX"] > 20:
        adx_score = 5

    score += adx_score

    # ======================
    # Bollinger
    # ======================

    boll_score = 0

    if last["close"] < last["BB_lower"]:
        boll_score = 5
    elif last["close"] > last["BB_upper"]:
        boll_score = -5

    score += boll_score

    # ======================
    # Support
    # ======================

    support_score = 0

    if abs(last["close"] - support) / support < 0.005:
        support_score = 10

    score += support_score

    # ======================
    # Trend
    # ======================

    score = (
        ema_score
        + macd_score
        + rsi_score
        + adx_score
        + volume_score
        + support_score
        + boll_score
    )

    # ======================
    # Action
    # ======================

    if score >= 80 and trend == "Bull":
        action = "🟢 強力做多"

    elif score >= 65 and trend == "Bull":
        action = "🟢 做多"

    elif score <= 20 and trend == "Bear":
        action = "🔴 強力做空"

    elif score <= 35 and trend == "Bear":
        action = "🔴 做空"

    else:
        action = "🟡 觀望"

    # Dashboard需要的評分細節
    reasons["EMA"] = ema_score
    reasons["MACD"] = macd_score
    reasons["RSI"] = rsi_score
    reasons["Volume"] = volume_score
    reasons["ADX"] = adx_score
    reasons["Support"] = support_score
    reasons["Bollinger"] = boll_score

    # 限制分數
    score = max(0, min(score, 100))

    return {
        "action": action,
        "confidence": score,
        "market_trend": trend,
        "score_detail": reasons,

        "reasons": [
            f"EMA：{ema_score}",
            f"MACD：{macd_score}",
            f"RSI：{rsi_score}",
            f"Volume：{volume_score}",
            f"ADX：{adx_score}",
            f"Bollinger：{boll_score}",
            f"Support：{support_score}"
        ]
    }