from decision_engine import make_decision


def signal(df, support, resistance):

    return make_decision(
        df,
        support,
        resistance
)