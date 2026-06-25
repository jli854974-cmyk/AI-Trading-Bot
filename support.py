import pandas as pd


def find_support_resistance(df):

    resistance = df["high"].rolling(20).max().iloc[-1]
    support = df["low"].rolling(20).min().iloc[-1]

    return support, resistance