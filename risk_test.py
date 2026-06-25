from risk import calculate_position_size

balance = 10000
risk = 1

entry = 61000
stop = 60500

size = calculate_position_size(
    balance,
    risk,
    entry,
    stop
)

print("建議倉位：", size)